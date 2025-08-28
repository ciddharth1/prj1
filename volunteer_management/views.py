from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Q, Count, Avg
from datetime import datetime, timedelta
import json
from django.views.decorators.http import require_POST

from .models import Volunteer, ServiceZone, VolunteerTask, TaskAssignment, Notification, VolunteerMatchingEngine
from .forms import VolunteerProfileForm, VolunteerTaskForm, TaskAssignmentForm
from donations.models import FoodDonation
from beneficiaries.models import Beneficiary

def is_admin(user):
    """Check if user is admin"""
    return user.is_authenticated and user.is_staff

def is_volunteer(user):
    """Check if user is a volunteer"""
    return user.is_authenticated and hasattr(user, 'volunteer_profile')

@login_required
def volunteer_dashboard(request):
    """Volunteer dashboard showing assigned tasks and statistics"""
    try:
        volunteer = request.user.volunteer_profile
    except Volunteer.DoesNotExist:
        messages.error(request, "You need to complete your volunteer profile first.")
        return redirect('volunteer_management:volunteer_profile')
    
    # Get volunteer's tasks
    assigned_tasks = TaskAssignment.objects.filter(volunteer=volunteer).select_related('task')
    pending_tasks = assigned_tasks.filter(accepted_at__isnull=True, declined_at__isnull=True)
    active_tasks = assigned_tasks.filter(accepted_at__isnull=False, completed_at__isnull=True)
    completed_tasks = assigned_tasks.filter(completed_at__isnull=False)
    urgent_tasks = assigned_tasks.filter(task__priority='urgent')
    
    # Get notifications
    notifications = Notification.objects.filter(volunteer=volunteer, is_read=False).order_by('-sent_at')[:5]
    
    # Calculate statistics
    try:
        total_hours = sum(float(task.task.estimated_duration_hours) for task in completed_tasks)
    except (ValueError, TypeError):
        total_hours = 0
    
    context = {
        'volunteer': volunteer,
        'pending_tasks': pending_tasks,
        'active_tasks': active_tasks,
        'completed_tasks': completed_tasks,
        'urgent_tasks': urgent_tasks,
        'notifications': notifications,
        'total_hours': total_hours,
        'GOOGLE_MAPS_API_KEY': getattr(settings, 'GOOGLE_MAPS_API_KEY', ''),
    }
    
    return render(request, 'volunteer_management/volunteer_dashboard.html', context)

@login_required
def volunteer_profile(request):
    """Volunteer profile management"""
    try:
        volunteer = request.user.volunteer_profile
    except Volunteer.DoesNotExist:
        volunteer = None
    
    if request.method == 'POST':
        form = VolunteerProfileForm(request.POST, instance=volunteer)
        
        if form.is_valid():
            volunteer = form.save(commit=False)
            volunteer.user = request.user
            volunteer.save()
            form.save_m2m()  # Save many-to-many relationships
            
            messages.success(request, "Volunteer profile updated successfully!")
            return redirect('volunteer_management:volunteer_dashboard')
    else:
        form = VolunteerProfileForm(instance=volunteer)
    
    from django.conf import settings
    
    context = {
        'form': form,
        'volunteer': volunteer,
        'GOOGLE_MAPS_API_KEY': getattr(settings, 'GOOGLE_MAPS_API_KEY', ''),
    }
    return render(request, 'volunteer_management/volunteer_profile.html', context)

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Admin dashboard for volunteer management"""
    # Get overall statistics
    total_volunteers = Volunteer.objects.filter(is_active=True).count()
    total_tasks = VolunteerTask.objects.count()
    pending_tasks = VolunteerTask.objects.filter(status='pending').count()
    urgent_tasks = VolunteerTask.objects.filter(priority='urgent').count()
    
    # Get service zones
    service_zones = ServiceZone.objects.filter(is_active=True)
    
    # Get recent tasks
    recent_tasks = VolunteerTask.objects.order_by('-created_at')[:10]
    
    # Get volunteer statistics
    volunteer_stats = Volunteer.objects.aggregate(
        avg_rating=Avg('rating'),
        avg_tasks_completed=Avg('total_tasks_completed'),
        avg_response_time=Avg('response_time_avg')
    )
    
    context = {
        'total_volunteers': total_volunteers,
        'total_tasks': total_tasks,
        'pending_tasks': pending_tasks,
        'urgent_tasks': urgent_tasks,
        'service_zones': service_zones,
        'recent_tasks': recent_tasks,
        'volunteer_stats': volunteer_stats,
    }
    
    return render(request, 'volunteer_management/admin_dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def task_management(request):
    """Task management for admins"""
    tasks = VolunteerTask.objects.all().order_by('-created_at')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        task_id = request.POST.get('task_id')
        
        if action and task_id:
            task = get_object_or_404(VolunteerTask, id=task_id)
            
            if action == 'assign_volunteers':
                # Use AI to find best volunteers
                best_volunteers = VolunteerMatchingEngine.find_best_volunteers(task)
                return JsonResponse({
                    'success': True,
                    'volunteers': [{'id': v.id, 'name': v.user.get_full_name(), 'score': v.reliability_score} for v in best_volunteers]
                })
    
    context = {
        'tasks': tasks,
    }
    return render(request, 'volunteer_management/task_management.html', context)

@login_required
@user_passes_test(is_admin)
def create_task(request):
    """Create new volunteer task"""
    if request.method == 'POST':
        form = VolunteerTaskForm(request.POST)
        if form.is_valid():
            task = form.save()
            
            # Auto-assign volunteers using AI
            best_volunteers = VolunteerMatchingEngine.find_best_volunteers(task)
            
            # Create assignments for top volunteers
            for volunteer in best_volunteers[:task.max_volunteers_needed]:
                assignment = TaskAssignment.objects.create(task=task, volunteer=volunteer)
                
                # Send notification
                Notification.objects.create(
                    volunteer=volunteer,
                    notification_type='task_assignment',
                    title=f'New Task Assignment: {task.title}',
                    message=f'You have been assigned a new {task.get_task_type_display()} task. Please review and accept.',
                    task=task
                )
            
            messages.success(request, f"Task '{task.title}' created and volunteers assigned!")
            return redirect('volunteer_management:task_management')
    else:
        form = VolunteerTaskForm()
    
    context = {
        'form': form,
    }
    return render(request, 'volunteer_management/create_task.html', context)

@login_required
@user_passes_test(is_volunteer)
def accept_task(request, assignment_id):
    """Volunteer accepts a task assignment"""
    assignment = get_object_or_404(TaskAssignment, id=assignment_id, volunteer=request.user.volunteer_profile)
    
    if request.method == 'POST':
        assignment.accepted_at = timezone.now()
        assignment.save()
        
        # Update task status
        task = assignment.task
        task.status = 'accepted'
        task.assigned_at = timezone.now()
        task.save()
        
        # Update volunteer response time
        volunteer = assignment.volunteer
        response_time = (assignment.accepted_at - assignment.assigned_at).total_seconds() / 60
        
        if volunteer.response_time_avg == 0:
            volunteer.response_time_avg = response_time
        else:
            volunteer.response_time_avg = (volunteer.response_time_avg + response_time) / 2
        
        volunteer.save()
        
        messages.success(request, f"Task '{task.title}' accepted successfully!")
        return redirect('volunteer_management:volunteer_dashboard')
    
    context = {
        'assignment': assignment,
    }
    return render(request, 'volunteer_management/accept_task.html', context)

@login_required
@user_passes_test(is_volunteer)
def decline_task(request, assignment_id):
    """Volunteer declines a task assignment"""
    assignment = get_object_or_404(TaskAssignment, id=assignment_id, volunteer=request.user.volunteer_profile)
    
    if request.method == 'POST':
        assignment.declined_at = timezone.now()
        assignment.save()
        
        # Find alternative volunteer
        task = assignment.task
        alternative_volunteers = VolunteerMatchingEngine.find_best_volunteers(task)
        
        # Remove already assigned volunteers
        assigned_volunteer_ids = [a.volunteer.id for a in task.taskassignment_set.all()]
        alternative_volunteers = [v for v in alternative_volunteers if v.id not in assigned_volunteer_ids]
        
        if alternative_volunteers:
            new_volunteer = alternative_volunteers[0]
            new_assignment = TaskAssignment.objects.create(task=task, volunteer=new_volunteer)
            
            # Send notification to new volunteer
            Notification.objects.create(
                volunteer=new_volunteer,
                notification_type='task_assignment',
                title=f'Task Reassignment: {task.title}',
                message=f'A task has been reassigned to you. Please review and accept.',
                task=task
            )
            
            messages.info(request, f"Task reassigned to {new_volunteer.user.get_full_name()}")
        else:
            task.status = 'pending'
            task.save()
            messages.warning(request, "No alternative volunteers found. Task is now pending.")
        
        return redirect('volunteer_management:volunteer_dashboard')
    
    context = {
        'assignment': assignment,
    }
    return render(request, 'volunteer_management/decline_task.html', context)

@login_required
@user_passes_test(is_volunteer)
def update_task_status(request, assignment_id):
    """Update task status (start, complete, etc.)"""
    assignment = get_object_or_404(TaskAssignment, id=assignment_id, volunteer=request.user.volunteer_profile)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'start':
            assignment.started_at = timezone.now()
            assignment.task.status = 'in_progress'
            assignment.task.save()
            assignment.save()
            messages.success(request, "Task started successfully!")
            
        elif action == 'complete':
            assignment.completed_at = timezone.now()
            assignment.task.status = 'completed'
            assignment.task.completed_at = timezone.now()
            assignment.task.save()
            assignment.save()
            
            # Update volunteer statistics
            volunteer = assignment.volunteer
            volunteer.total_tasks_completed += 1
            volunteer.save()
            
            messages.success(request, "Task completed successfully!")
        
        return redirect('volunteer_management:volunteer_dashboard')
    
    context = {
        'assignment': assignment,
    }
    return render(request, 'volunteer_management/update_task_status.html', context)

@login_required
@user_passes_test(is_admin)
def create_service_zones(request):
    """Create service zones using AI clustering"""
    if request.method == 'POST':
        num_zones = int(request.POST.get('num_zones', 5))
        
        # Get all active volunteers
        volunteers = Volunteer.objects.filter(is_active=True)
        
        if volunteers.count() < num_zones:
            messages.error(request, f"Not enough volunteers ({volunteers.count()}) for {num_zones} zones.")
            return redirect('volunteer_management:admin_dashboard')
        
        # Create zones using AI
        zones = VolunteerMatchingEngine.create_service_zones(volunteers, num_zones)
        
        # Save zones to database
        created_zones = []
        for zone in zones:
            zone.save()
            
            # Assign volunteers to zones based on proximity
            for volunteer in volunteers:
                # Simple distance calculation (can be improved)
                distance = ((float(volunteer.longitude) - float(zone.center_longitude))**2 + 
                           (float(volunteer.latitude) - float(zone.center_latitude))**2)**0.5
                
                if distance * 111 <= float(zone.radius_km):  # Convert degrees to km
                    zone.volunteers.add(volunteer)
            
            created_zones.append(zone)
        
        messages.success(request, f"Created {len(created_zones)} service zones using AI clustering!")
        return redirect('volunteer_management:admin_dashboard')
    
    return render(request, 'volunteer_management/create_service_zones.html')

@login_required
def mark_notification_read(request, notification_id):
    """Mark notification as read"""
    notification = get_object_or_404(Notification, id=notification_id, volunteer=request.user.volunteer_profile)
    notification.is_read = True
    notification.read_at = timezone.now()
    notification.save()
    
    return JsonResponse({'success': True})

def volunteer_locations_api(request):
    """API endpoint to get volunteer locations for mapping"""
    if request.method == 'GET':
        volunteers = Volunteer.objects.filter(is_active=True)
        data = []
        
        for volunteer in volunteers:
            if volunteer.latitude and volunteer.longitude:
                data.append({
                    'id': volunteer.id,
                    'name': volunteer.user.get_full_name(),
                    'latitude': float(volunteer.latitude),
                    'longitude': float(volunteer.longitude),
                    'skills': volunteer.skills,
                    'reliability_score': float(volunteer.reliability_score),
                })
        
        return JsonResponse({'volunteers': data})
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

def api_task_locations(request):
    """API endpoint for task locations (for map visualization)"""
    if request.method == 'GET':
        tasks = VolunteerTask.objects.all().select_related('food_donation', 'beneficiary')
        data = []
        
        for task in tasks:
            if task.pickup_latitude and task.pickup_longitude:
                data.append({
                    'id': task.id,
                    'title': task.title,
                    'type': task.get_task_type_display(),
                    'priority': task.get_priority_display(),
                    'status': task.get_status_display(),
                    'pickup_latitude': float(task.pickup_latitude),
                    'pickup_longitude': float(task.pickup_longitude),
                    'delivery_latitude': float(task.delivery_latitude) if task.delivery_latitude else None,
                    'delivery_longitude': float(task.delivery_longitude) if task.delivery_longitude else None,
                    'urgency_score': float(task.urgency_score),
                    'deadline': task.deadline.isoformat(),
                })
        
        return JsonResponse({'tasks': data})
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

# === Missing API endpoints used by static/js/volunteer-dashboard.js ===

def api_service_zones(request):
    """Return active service zones with basic coverage metrics"""
    if request.method == 'GET':
        zones = ServiceZone.objects.filter(is_active=True).prefetch_related('volunteers')
        data = []
        for zone in zones:
            try:
                coverage = float(zone.calculate_coverage_score())
            except Exception:
                coverage = 0.0
            data.append({
                'id': zone.id,
                'name': zone.name,
                'center_latitude': float(zone.center_latitude),
                'center_longitude': float(zone.center_longitude),
                'radius_km': float(zone.radius_km),
                'volunteers': [{'id': v.id} for v in zone.volunteers.all()],
                'coverage': coverage,
            })
        return JsonResponse({'zones': data})
    return JsonResponse({'error': 'Method not allowed'}, status=405)

@login_required
@require_POST
def api_assign_task(request):
    """Assign a volunteer to a task. Body: {task_id, volunteer_id}"""
    try:
        payload = json.loads(request.body or '{}')
        task_id = payload.get('task_id')
        volunteer_id = payload.get('volunteer_id')
        if not task_id:
            return JsonResponse({'error': 'task_id is required'}, status=400)
        task = get_object_or_404(VolunteerTask, id=task_id)
        # If volunteer_id not provided, auto-match using matching engine
        if not volunteer_id:
            lat = float(task.pickup_latitude) if task.pickup_latitude is not None else (float(task.delivery_latitude) if task.delivery_latitude is not None else None)
            lng = float(task.pickup_longitude) if task.pickup_longitude is not None else (float(task.delivery_longitude) if task.delivery_longitude is not None else None)
            if lat is None or lng is None:
                return JsonResponse({'error': 'Task has no location to match against'}, status=400)
            try:
                matches = VolunteerMatchingEngine.find_best_volunteers(lat, lng, count=1)
            except Exception as e:
                return JsonResponse({'error': f'Matching failed: {e}'}, status=500)
            if not matches:
                return JsonResponse({'error': 'No suitable volunteers found'}, status=404)
            volunteer = matches[0]['volunteer'] if isinstance(matches[0], dict) and 'volunteer' in matches[0] else matches[0]
        else:
            volunteer = get_object_or_404(Volunteer, id=volunteer_id)
        assignment, created = TaskAssignment.objects.get_or_create(task=task, volunteer=volunteer)
        if task.status == 'pending':
            task.status = 'assigned'
            task.assigned_at = timezone.now()
            task.save()
        return JsonResponse({'success': True, 'assignment_id': assignment.id, 'created': created})
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

@login_required
@require_POST
def api_update_task_status(request, task_id):
    """Update a task status. Body: {status} with one of VolunteerTask.STATUS_CHOICES keys"""
    try:
        payload = json.loads(request.body or '{}')
        status_value = payload.get('status')
        valid_status = [s[0] for s in VolunteerTask.STATUS_CHOICES]
        if status_value not in valid_status:
            return JsonResponse({'error': 'Invalid status'}, status=400)
        task = get_object_or_404(VolunteerTask, id=task_id)
        task.status = status_value
        if status_value == 'completed':
            task.completed_at = timezone.now()
        task.save()
        return JsonResponse({'success': True})
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
