from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
import json
from .models import FoodDonation, Connection
from .forms import FoodDonationForm
from beneficiaries.models import Beneficiary
from ngos.models import NGOProfile
import math

# Create your views here.

@login_required
def dashboard(request):
    # Get available food donations
    available_donations = FoodDonation.objects.filter(status='available').order_by('-created_at')
    
    # Get active beneficiaries
    active_beneficiaries = Beneficiary.objects.filter(is_active=True)
    
    # Get nearby NGOs (within 50km)
    user_lat = getattr(request.user, 'latitude', None) or 0
    user_lng = getattr(request.user, 'longitude', None) or 0
    
    nearby_ngos = []
    if user_lat and user_lng:
        for ngo in NGOProfile.objects.filter(is_active=True):
            distance = calculate_distance(user_lat, user_lng, ngo.latitude, ngo.longitude)
            if distance <= 50:  # 50km radius
                nearby_ngos.append({
                    'ngo': ngo,
                    'distance': round(distance, 2)
                })
        nearby_ngos.sort(key=lambda x: x['distance'])
    
    # Separate vegetarian and non-vegetarian donations
    veg_donations = available_donations.filter(category='vegetarian')
    non_veg_donations = available_donations.filter(category='non_vegetarian')
    
    # Get all active NGOs
    all_ngos = NGOProfile.objects.filter(is_active=True)[:5]
    
    # AI removed: no prediction updates
    
    # Calculate spoilage statistics
    urgent_donations = []
    critical_count = 0
    expired_count = 0
    
    for donation in available_donations:
        countdown_data = donation.expiry_countdown_data
        urgency = countdown_data['urgency_level']
        
        if urgency in ['critical', 'urgent']:
            urgent_donations.append(donation)
        if urgency == 'critical':
            critical_count += 1
        elif urgency == 'expired':
            expired_count += 1
    
    context = {
        'veg_donations': veg_donations,
        'non_veg_donations': non_veg_donations,
        'beneficiaries': active_beneficiaries,
        'nearby_ngos': nearby_ngos[:5],  # Top 5 nearest
        'all_ngos': all_ngos,
        'total_donations': available_donations.count(),
        'urgent_donations': urgent_donations,
        'critical_count': critical_count,
        'expired_count': expired_count,
        'total_beneficiaries': active_beneficiaries.count(),
        'GOOGLE_MAPS_API_KEY': getattr(settings, 'GOOGLE_MAPS_API_KEY', ''),
    }
    
    return render(request, 'donations/dashboard.html', context)

@login_required
def add_donation(request):
    if request.method == 'POST':
        form = FoodDonationForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                donation = form.save(commit=False)
                donation.donor = request.user
                
                # Ensure required fields have values
                if not donation.cooking_time:
                    donation.cooking_time = timezone.now()
                if not donation.latitude or not donation.longitude:
                    # Set default coordinates if not provided
                    donation.latitude = 28.6139  # Delhi default
                    donation.longitude = 77.2090
                if not donation.location_name:
                    donation.location_name = "Location not specified"
                if not donation.weight_kg or donation.weight_kg <= 0:
                    donation.weight_kg = 1.0  # Default weight
                
                # Set default values for new fields if missing
                if not donation.food_type:
                    donation.food_type = 'other'
                if not donation.storage_temperature:
                    donation.storage_temperature = 'room_temperature'
                if not donation.packaging_condition:
                    donation.packaging_condition = 'sealed'
                
                donation.save()
                # Broadcast to all NGOs via Channels
                try:
                    channel_layer = get_channel_layer()
                    if channel_layer is not None:
                        async_to_sync(channel_layer.group_send)(
                            "ngo_all",
                            {
                                "type": "ngo_event",
                                "data": {
                                    "event": "new_donation",
                                    "donation_id": donation.id,
                                    "title": donation.title,
                                    "category": donation.category,
                                    "weight_kg": float(donation.weight_kg or 0),
                                    "location_name": donation.location_name,
                                    "latitude": float(donation.latitude or 0),
                                    "longitude": float(donation.longitude or 0),
                                    "created_at": donation.created_at.isoformat() if hasattr(donation, 'created_at') and donation.created_at else timezone.now().isoformat(),
                                },
                            },
                        )
                except Exception as e:
                    # Log but don't block donation flow
                    print(f"WS broadcast failed: {e}")
                
                messages.success(request, 'Food donation added successfully!')
                return redirect('donations:dashboard')
            except Exception as e:
                messages.error(request, f'Error saving donation: {str(e)}')
                print(f"Donation save error: {e}")
        else:
            messages.error(request, 'Please correct the errors below.')
            print(f"Form errors: {form.errors}")
    else:
        form = FoodDonationForm()
    
    return render(request, 'donations/add_donation.html', {'form': form})

@login_required
def donation_detail(request, donation_id):
    donation = get_object_or_404(FoodDonation, id=donation_id)
    return render(request, 'donations/donation_detail.html', {'donation': donation})

@login_required
def edit_donation(request, donation_id):
    donation = get_object_or_404(FoodDonation, id=donation_id, donor=request.user)
    
    if request.method == 'POST':
        form = FoodDonationForm(request.POST, request.FILES, instance=donation)
        if form.is_valid():
            form.save()
            messages.success(request, 'Donation updated successfully!')
            return redirect('donations:donation_detail', donation_id=donation.id)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = FoodDonationForm(instance=donation)
    
    return render(request, 'donations/edit_donation.html', {'form': form, 'donation': donation})

@login_required
def delete_donation(request, donation_id):
    donation = get_object_or_404(FoodDonation, id=donation_id, donor=request.user)
    if request.method == 'POST':
        donation.delete()
        messages.success(request, 'Donation deleted successfully!')
        return redirect('donations:dashboard')
    
    return render(request, 'donations/delete_donation.html', {'donation': donation})

@login_required
@require_POST
def expire_donation(request, donation_id):
    """Mark a donation as expired via AJAX"""
    try:
        donation = get_object_or_404(FoodDonation, id=donation_id)
        # Only donor (owner) or staff can expire
        if not (request.user.is_staff or donation.donor_id == request.user.id):
            return JsonResponse({'success': False, 'message': 'Forbidden'}, status=403)
        
        # Parse JSON data
        data = json.loads(request.body)
        
        if data.get('expired'):
            donation.status = 'expired'
            donation.save()
            
            return JsonResponse({
                'success': True,
                'message': 'Donation marked as expired',
                'donation_id': donation_id
            })
        
        return JsonResponse({
            'success': False,
            'message': 'Invalid request data'
        }, status=400)
        
    except FoodDonation.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'Donation not found'
        }, status=404)
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Server error: {str(e)}'
        }, status=500)

def calculate_distance(lat1, lng1, lat2, lng2):
    """Calculate distance between two points using Haversine formula"""
    R = 6371  # Earth's radius in kilometers
    
    lat1, lng1, lat2, lng2 = map(math.radians, [lat1, lng1, lat2, lng2])
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c
