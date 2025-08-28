#!/usr/bin/env python
"""
Script to create test volunteers and volunteer tasks for the volunteer management system.
Run this script to populate the database with sample data.

Usage: python create_test_volunteers.py
"""

import os
import sys
import django
from datetime import datetime, timedelta
from decimal import Decimal

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib.auth import get_user_model
from volunteer_management.models import Volunteer, VolunteerTask, TaskAssignment, Notification, ServiceZone
from donations.models import FoodDonation
from beneficiaries.models import Beneficiary

User = get_user_model()

def create_test_volunteers():
    """Create test volunteers with different skills and locations"""
    
    volunteers_data = [
        {
            'username': 'volunteer1',
            'email': 'volunteer1@example.com',
            'first_name': 'Alice',
            'last_name': 'Johnson',
            'phone': '+1234567890',
            'address': '123 Main St, City Center',
            'lat': 40.7128,
            'lng': -74.0060,
            'skills': ['driver', 'deliverer'],
            'availability': ['weekday_morning', 'weekend_afternoon'],
            'max_distance': 15.0
        },
        {
            'username': 'volunteer2',
            'email': 'volunteer2@example.com',
            'first_name': 'Bob',
            'last_name': 'Smith',
            'phone': '+1234567891',
            'address': '456 Oak Ave, Downtown',
            'lat': 40.7589,
            'lng': -73.9851,
            'skills': ['packer', 'cook'],
            'availability': ['weekday_evening', 'weekend_morning'],
            'max_distance': 20.0
        },
        {
            'username': 'volunteer3',
            'email': 'volunteer3@example.com',
            'first_name': 'Carol',
            'last_name': 'Davis',
            'phone': '+1234567892',
            'address': '789 Pine St, Uptown',
            'lat': 40.7831,
            'lng': -73.9712,
            'skills': ['coordinator', 'admin'],
            'availability': ['flexible'],
            'max_distance': 25.0
        },
        {
            'username': 'volunteer4',
            'email': 'volunteer4@example.com',
            'first_name': 'David',
            'last_name': 'Wilson',
            'phone': '+1234567893',
            'address': '321 Elm St, Midtown',
            'lat': 40.7505,
            'lng': -73.9934,
            'skills': ['driver', 'coordinator'],
            'availability': ['weekday_afternoon', 'weekend_evening'],
            'max_distance': 30.0
        },
        {
            'username': 'volunteer5',
            'email': 'volunteer5@example.com',
            'first_name': 'Eva',
            'last_name': 'Brown',
            'phone': '+1234567894',
            'address': '654 Maple Ave, Brooklyn',
            'lat': 40.6782,
            'lng': -73.9442,
            'skills': ['cook', 'packer', 'deliverer'],
            'availability': ['weekday_morning', 'weekday_evening'],
            'max_distance': 18.0
        }
    ]
    
    created_volunteers = []
    
    for vol_data in volunteers_data:
        # Create user if doesn't exist
        user, created = User.objects.get_or_create(
            username=vol_data['username'],
            defaults={
                'email': vol_data['email'],
                'first_name': vol_data['first_name'],
                'last_name': vol_data['last_name'],
                'is_active': True
            }
        )
        
        if created:
            user.set_password('volunteer123')
            user.save()
            print(f"Created user: {user.username}")
        
        # Create volunteer profile if doesn't exist
        volunteer, created = Volunteer.objects.get_or_create(
            user=user,
            defaults={
                'phone_number': vol_data['phone'],
                'address': vol_data['address'],
                'latitude': Decimal(str(vol_data['lat'])),
                'longitude': Decimal(str(vol_data['lng'])),
                'skills': vol_data['skills'],
                'availability': vol_data['availability'],
                'max_distance_km': Decimal(str(vol_data['max_distance'])),
                'is_active': True,
                'rating': Decimal('4.5'),
                'total_tasks_completed': 0
            }
        )
        
        if created:
            print(f"Created volunteer profile: {volunteer}")
            created_volunteers.append(volunteer)
        else:
            created_volunteers.append(volunteer)
    
    return created_volunteers

def create_test_tasks(volunteers):
    """Create test volunteer tasks"""
    
    # Get some existing food donations and beneficiaries if available
    food_donations = list(FoodDonation.objects.all()[:3])
    beneficiaries = list(Beneficiary.objects.all()[:3])
    
    tasks_data = [
        {
            'title': 'Urgent Food Pickup - Restaurant Surplus',
            'description': 'Pick up surplus food from downtown restaurant. Must be completed within 2 hours.',
            'task_type': 'pickup',
            'priority': 'urgent',
            'pickup_lat': 40.7580,
            'pickup_lng': -73.9855,
            'delivery_lat': 40.7505,
            'delivery_lng': -73.9934,
            'required_skills': ['driver', 'deliverer'],
            'duration': 2.0,
            'max_volunteers': 1,
            'hours_from_now': 1
        },
        {
            'title': 'Food Packaging for Distribution',
            'description': 'Package donated groceries into family-sized portions for distribution.',
            'task_type': 'packing',
            'priority': 'high',
            'pickup_lat': 40.7831,
            'pickup_lng': -73.9712,
            'required_skills': ['packer'],
            'duration': 3.0,
            'max_volunteers': 2,
            'hours_from_now': 4
        },
        {
            'title': 'Community Kitchen Coordination',
            'description': 'Coordinate volunteers for community kitchen meal preparation.',
            'task_type': 'coordination',
            'priority': 'medium',
            'pickup_lat': 40.7128,
            'pickup_lng': -74.0060,
            'required_skills': ['coordinator', 'cook'],
            'duration': 4.0,
            'max_volunteers': 1,
            'hours_from_now': 8
        },
        {
            'title': 'Food Delivery to Seniors',
            'description': 'Deliver prepared meals to elderly residents in the area.',
            'task_type': 'delivery',
            'priority': 'high',
            'pickup_lat': 40.7589,
            'pickup_lng': -73.9851,
            'delivery_lat': 40.6782,
            'delivery_lng': -73.9442,
            'required_skills': ['driver', 'deliverer'],
            'duration': 2.5,
            'max_volunteers': 1,
            'hours_from_now': 6
        },
        {
            'title': 'Meal Preparation for Shelter',
            'description': 'Prepare hot meals for homeless shelter residents.',
            'task_type': 'cooking',
            'priority': 'medium',
            'pickup_lat': 40.7505,
            'pickup_lng': -73.9934,
            'required_skills': ['cook'],
            'duration': 5.0,
            'max_volunteers': 2,
            'hours_from_now': 12
        }
    ]
    
    created_tasks = []
    
    for i, task_data in enumerate(tasks_data):
        deadline = datetime.now() + timedelta(hours=task_data['hours_from_now'])
        
        task = VolunteerTask.objects.create(
            title=task_data['title'],
            description=task_data['description'],
            task_type=task_data['task_type'],
            priority=task_data['priority'],
            status='pending',
            pickup_latitude=Decimal(str(task_data['pickup_lat'])),
            pickup_longitude=Decimal(str(task_data['pickup_lng'])),
            delivery_latitude=Decimal(str(task_data.get('delivery_lat', task_data['pickup_lat']))),
            delivery_longitude=Decimal(str(task_data.get('delivery_lng', task_data['pickup_lng']))),
            required_skills=task_data['required_skills'],
            estimated_duration_hours=Decimal(str(task_data['duration'])),
            max_volunteers_needed=task_data['max_volunteers'],
            deadline=deadline,
            food_donation=food_donations[i % len(food_donations)] if food_donations else None,
            beneficiary=beneficiaries[i % len(beneficiaries)] if beneficiaries else None
        )
        
        print(f"Created task: {task.title}")
        created_tasks.append(task)
    
    return created_tasks

def create_task_assignments(volunteers, tasks):
    """Create task assignments and notifications"""
    
    assignments_data = [
        (0, 0),  # Alice -> Urgent Food Pickup
        (1, 1),  # Bob -> Food Packaging
        (2, 2),  # Carol -> Community Kitchen Coordination
        (3, 3),  # David -> Food Delivery
        (4, 4),  # Eva -> Meal Preparation
    ]
    
    for vol_idx, task_idx in assignments_data:
        if vol_idx < len(volunteers) and task_idx < len(tasks):
            volunteer = volunteers[vol_idx]
            task = tasks[task_idx]
            
            # Create assignment
            assignment, created = TaskAssignment.objects.get_or_create(
                task=task,
                volunteer=volunteer,
                defaults={'assigned_at': datetime.now()}
            )
            
            if created:
                print(f"Assigned {volunteer.user.get_full_name()} to {task.title}")
                
                # Update task status
                task.status = 'assigned'
                task.save()
                
                # Create notification
                Notification.objects.create(
                    volunteer=volunteer,
                    notification_type='task_assignment',
                    title=f'New Task Assignment: {task.title}',
                    message=f'You have been assigned a new {task.get_task_type_display()} task. '
                           f'Priority: {task.get_priority_display()}. '
                           f'Deadline: {task.deadline.strftime("%Y-%m-%d %H:%M")}. '
                           f'Please review and accept.',
                    task=task,
                    is_read=False
                )
                
                print(f"Created notification for {volunteer.user.get_full_name()}")

def create_service_zones(volunteers):
    """Create service zones"""
    
    zones_data = [
        {
            'name': 'Downtown Zone',
            'center_lat': 40.7580,
            'center_lng': -73.9855,
            'radius': 5.0
        },
        {
            'name': 'Midtown Zone',
            'center_lat': 40.7505,
            'center_lng': -73.9934,
            'radius': 4.0
        },
        {
            'name': 'Uptown Zone',
            'center_lat': 40.7831,
            'center_lng': -73.9712,
            'radius': 6.0
        }
    ]
    
    for zone_data in zones_data:
        zone, created = ServiceZone.objects.get_or_create(
            name=zone_data['name'],
            defaults={
                'center_latitude': Decimal(str(zone_data['center_lat'])),
                'center_longitude': Decimal(str(zone_data['center_lng'])),
                'radius_km': Decimal(str(zone_data['radius'])),
                'is_active': True
            }
        )
        
        if created:
            # Add volunteers to zone based on proximity
            for volunteer in volunteers:
                # Simple distance check (can be improved)
                distance = ((float(volunteer.longitude) - zone_data['center_lng'])**2 + 
                           (float(volunteer.latitude) - zone_data['center_lat'])**2)**0.5
                
                if distance * 111 <= zone_data['radius']:  # Convert degrees to km
                    zone.volunteers.add(volunteer)
            
            print(f"Created service zone: {zone.name} with {zone.volunteers.count()} volunteers")

def main():
    """Main function to create all test data"""
    print("Creating test data for volunteer management system...")
    print("=" * 50)
    
    # Create volunteers
    print("\n1. Creating test volunteers...")
    volunteers = create_test_volunteers()
    print(f"Created {len(volunteers)} volunteers")
    
    # Create tasks
    print("\n2. Creating test tasks...")
    tasks = create_test_tasks(volunteers)
    print(f"Created {len(tasks)} tasks")
    
    # Create assignments
    print("\n3. Creating task assignments...")
    create_task_assignments(volunteers, tasks)
    
    # Create service zones
    print("\n4. Creating service zones...")
    create_service_zones(volunteers)
    
    print("\n" + "=" * 50)
    print("Test data creation completed!")
    print("\nYou can now:")
    print("1. Visit /admin/volunteer_management/ to see the data")
    print("2. Login as volunteers (password: volunteer123):")
    for vol in volunteers[:3]:
        print(f"   - Username: {vol.user.username}")
    print("3. Visit /volunteers/dashboard/ as a volunteer")
    print("4. Visit /volunteers/admin-dashboard/ as admin")

if __name__ == '__main__':
    main()
