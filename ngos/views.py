from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import user_passes_test
from donations.models import FoodDonation, Connection
from donations.notifications import send_delivery_update, NotificationService
from beneficiaries.models import Beneficiary
from .models import NGOProfile, DeliveryTracking
from .forms import NGOProfileForm
from donations.utils import calculate_distance
import json

@login_required
def ngo_dashboard(request):
    if not request.user.is_ngo:
        messages.error(request, 'Access denied. NGO access required.')
        return redirect('donations:dashboard')
    
    # Get available food donations
    available_donations = FoodDonation.objects.filter(status='available').order_by('-created_at')
    
    # Get active beneficiaries
    active_beneficiaries = Beneficiary.objects.filter(is_active=True)
    
    # Get connections managed by this NGO
    managed_connections = Connection.objects.filter(ngo=request.user).order_by('-connected_at')
    
    # Separate vegetarian and non-vegetarian donations
    veg_donations = available_donations.filter(category='vegetarian')
    non_veg_donations = available_donations.filter(category='non_vegetarian')
    
    # Get delivered connections today
    from datetime import date
    delivered_today = managed_connections.filter(
        status='delivered',
        delivered_at__date=date.today()
    ).count()
    
    # Get NGO profile for AI recommendations
    try:
        ngo_profile = request.user.ngo_profile
        
        # Get AI-powered donation recommendations
        ai_recommendations = []
        for donation in available_donations[:10]:  # Top 10 for performance
            # ngo_scores = ai_dispatch.find_optimal_ngos(donation, max_ngos=1)  # Functionality moved to utils.py
            ngo_scores = []  # Temporarily disabled AI dispatch
            if ngo_scores and ngo_scores[0]['ngo'].id == ngo_profile.id:
                ai_recommendations.append({
                    'donation': donation,
                    'score_data': ngo_scores[0]
                })
        
        # Sort by AI score
        ai_recommendations.sort(key=lambda x: x['score_data']['total_score'], reverse=True)
        
    except NGOProfile.DoesNotExist:
        ngo_profile = None
        ai_recommendations = []

    context = {
        'veg_donations': veg_donations,
        'non_veg_donations': non_veg_donations,
        'beneficiaries': active_beneficiaries,
        'managed_connections': managed_connections,
        'total_donations': available_donations.count(),
        'total_beneficiaries': active_beneficiaries.count(),
        'total_connections': managed_connections.count(),
        'delivered_today': delivered_today,
        'ngo_profile': ngo_profile,
        'ai_recommendations': ai_recommendations[:5],  # Top 5 AI recommendations
    }
    
    return render(request, 'ngos/ngo_dashboard.html', context)

@login_required
def ngo_profile(request):
    if not request.user.is_ngo:
        messages.error(request, 'Access denied. NGO access required.')
        return redirect('home')
    
    try:
        profile = request.user.ngo_profile
        is_new_profile = False
    except NGOProfile.DoesNotExist:
        profile = None
        is_new_profile = True
    
    if request.method == 'POST':
        if profile:
            form = NGOProfileForm(request.POST, instance=profile)
        else:
            form = NGOProfileForm(request.POST)
        
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            profile.save()
            
            if is_new_profile:
                messages.success(request, 'Welcome! Your NGO profile has been created and added to the map. You can now access the NGO dashboard.')
                return redirect('ngos:ngo_dashboard')
            else:
                messages.success(request, 'NGO profile updated successfully! Your location has been updated on the map.')
                return redirect('ngos:ngo_profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        if profile:
            form = NGOProfileForm(instance=profile)
        else:
            form = NGOProfileForm()
    
    return render(request, 'ngos/ngo_profile.html', {
        'form': form, 
        'profile': profile,
        'is_new_profile': is_new_profile
    })

@login_required
def connect_donation(request, donation_id, beneficiary_id):
    if not request.user.is_ngo:
        messages.error(request, 'Access denied. NGO access required.')
        return redirect('donations:dashboard')
    
    donation = get_object_or_404(FoodDonation, id=donation_id, status='available')
    beneficiary = get_object_or_404(Beneficiary, id=beneficiary_id, is_active=True)
    
    if request.method == 'POST':
        # Check if connection already exists
        if Connection.objects.filter(food_donation=donation, beneficiary=beneficiary).exists():
            messages.error(request, 'This connection already exists.')
            return redirect('ngos:ngo_dashboard')
        
        # Create connection
        connection = Connection.objects.create(
            food_donation=donation,
            beneficiary=beneficiary,
            ngo=request.user
        )
        
        # Update donation status
        donation.status = 'connected'
        donation.save()
        
        messages.success(request, f'Successfully connected {donation.title} to {beneficiary.name}')
        return redirect('ngos:ngo_dashboard')
    
    return render(request, 'ngos/connect_donation.html', {
        'donation': donation,
        'beneficiary': beneficiary
    })

@login_required
def update_connection_status(request, connection_id):
    if not request.user.is_ngo:
        messages.error(request, 'Access denied. NGO access required.')
        return redirect('donations:dashboard')
    
    connection = get_object_or_404(Connection, id=connection_id, ngo=request.user)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Connection.STATUS_CHOICES):
            connection.status = new_status
            if new_status == 'delivered':
                connection.delivered_at = timezone.now()
                connection.food_donation.status = 'delivered'
                connection.food_donation.save()
            connection.save()
            messages.success(request, 'Connection status updated successfully!')
        else:
            messages.error(request, 'Invalid status.')
    
    return redirect('ngos:ngo_dashboard')

@login_required
def ngo_map_data(request):
    """API endpoint to get NGO locations for map markers"""
    ngos = NGOProfile.objects.filter(is_active=True).select_related('user')
    ngo_data = []
    
    for ngo in ngos:
        ngo_data.append({
            'id': ngo.id,
            'organization_name': ngo.organization_name,
            'latitude': float(ngo.latitude),
            'longitude': float(ngo.longitude),
            'address': ngo.address,
            'description': ngo.description,
            'contact_person': ngo.contact_person,
            'phone_number': ngo.phone_number,
            'email': ngo.email,
            'is_verified': ngo.is_verified
        })
    
    return JsonResponse({'ngos': ngo_data})

@login_required
def unavailable_food_data(request):
    """API endpoint to get unavailable food locations for map markers"""
    from donations.models import FoodDonation
    
    unavailable_donations = FoodDonation.objects.exclude(status='available')
    food_data = []
    
    for donation in unavailable_donations:
        food_data.append({
            'id': donation.id,
            'title': donation.title,
            'latitude': float(donation.latitude),
            'longitude': float(donation.longitude),
            'location_name': donation.location_name,
            'status': donation.get_status_display(),
            'category': donation.category
        })
    
    return JsonResponse({'donations': food_data})

@login_required
def active_deliveries_data(request):
    """API endpoint to get active delivery locations for live tracking"""
    if not request.user.is_ngo:
        return JsonResponse({'error': 'Access denied'}, status=403)
    
    try:
        ngo_profile = request.user.ngo_profile
        active_deliveries = DeliveryTracking.objects.filter(
            ngo=ngo_profile,
            status__in=['assigned', 'picked_up', 'in_transit']
        ).select_related('food_donation', 'beneficiary', 'volunteer')
        
        delivery_data = []
        for delivery in active_deliveries:
            data = {
                'id': delivery.id,
                'food_title': delivery.food_donation.title,
                'beneficiary_name': delivery.beneficiary.name,
                'status': delivery.get_status_display(),
                'pickup_lat': float(delivery.food_donation.latitude),
                'pickup_lng': float(delivery.food_donation.longitude),
                'delivery_lat': float(delivery.beneficiary.latitude),
                'delivery_lng': float(delivery.beneficiary.longitude),
                'assigned_at': delivery.assigned_at.isoformat(),
            }
            
            if delivery.current_latitude and delivery.current_longitude:
                data['current_lat'] = float(delivery.current_latitude)
                data['current_lng'] = float(delivery.current_longitude)
                data['last_update'] = delivery.last_location_update.isoformat() if delivery.last_location_update else None
            
            if delivery.volunteer:
                data['volunteer_name'] = delivery.volunteer.user.get_full_name()
            
            delivery_data.append(data)
        
        return JsonResponse({'deliveries': delivery_data})
    except NGOProfile.DoesNotExist:
        return JsonResponse({'error': 'NGO profile not found'}, status=404)

@csrf_exempt
@login_required
def update_delivery_location(request, delivery_id):
    """API endpoint to update delivery location (for volunteers)"""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    
    try:
        data = json.loads(request.body)
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        
        if not latitude or not longitude:
            return JsonResponse({'error': 'Latitude and longitude required'}, status=400)
        
        delivery = get_object_or_404(DeliveryTracking, id=delivery_id)
        
        # Check if user has permission to update this delivery
        if not (request.user.is_ngo or 
                (hasattr(request.user, 'volunteer_profile') and 
                 delivery.volunteer and delivery.volunteer.user == request.user)):
            return JsonResponse({'error': 'Permission denied'}, status=403)
        
        delivery.update_location(latitude, longitude)
        
        return JsonResponse({
            'success': True,
            'message': 'Location updated successfully',
            'last_update': delivery.last_location_update.isoformat()
        })
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
def create_delivery_tracking(request, connection_id):
    connection = get_object_or_404(Connection, id=connection_id)
    
    # Check permission - only the assigned NGO can create tracking
    if request.user != connection.ngo:
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    # Check if tracking already exists
    if hasattr(connection, 'delivery_tracking'):
        return JsonResponse({
            'status': 'exists',
            'tracking_id': connection.delivery_tracking.id
        })
    
    # Create new tracking
    tracking = DeliveryTracking.objects.create(
        food_donation=connection.food_donation,
        beneficiary=connection.beneficiary,
        ngo=request.user.ngo_profile,
        status='assigned',
        current_latitude=connection.food_donation.latitude,
        current_longitude=connection.food_donation.longitude,
        last_location_update=timezone.now()
    )
    
    # Update connection status
    connection.status = 'assigned'
    connection.save()
    
    # Notify volunteer if assigned
    if connection.volunteer:
        tracking.volunteer = connection.volunteer
        tracking.save()
        
        # Send notification to volunteer
        NotificationService.notify_volunteer_assignment(
            volunteer=connection.volunteer,
            tracking=tracking
        )
    
    return JsonResponse({
        'status': 'created',
        'tracking_id': tracking.id
    })

def delivery_tracking(request, tracking_id):
    """View for tracking a specific delivery"""
    tracking = get_object_or_404(DeliveryTracking, id=tracking_id)
    
    # Check permissions
    if not (request.user.is_staff or 
            request.user == tracking.ngo.user or
            (hasattr(request.user, 'volunteer_profile') and 
             request.user.volunteer_profile == tracking.volunteer)):
        return HttpResponseForbidden("You don't have permission to view this page.")
    
    # Get related data
    context = {
        'delivery': tracking,
        'is_volunteer': hasattr(request.user, 'volunteer_profile') and 
                        request.user.volunteer_profile == tracking.volunteer,
        'is_ngo': request.user == tracking.ngo.user,
    }
    
    return render(request, 'ngos/delivery_tracking.html', context)
