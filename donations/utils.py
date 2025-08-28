import math
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags

def calculate_distance(lat1, lng1, lat2, lng2):
    """Calculate distance between two points using Haversine formula"""
    R = 6371  # Earth's radius in kilometers
    
    lat1, lng1, lat2, lng2 = map(math.radians, [float(lat1), float(lng1), float(lat2), float(lng2)])
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c

def send_ngo_notification(ngo, donation):
    """Send email notification to NGO about new donation"""
    try:
        subject = f'New Food Donation Available - {donation.title}'
        message = f'''
        A new food donation is available near your location:
        
        Title: {donation.title}
        Description: {donation.description}
        Quantity: {donation.quantity}
        Weight: {donation.weight_kg} kg
        Location: {donation.location_name}
        Expires: {donation.expiration_date}
        
        Please log in to your dashboard to view details and coordinate pickup.
        '''
        
        # Send email
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[ngo.user.email],
            fail_silently=True,
        )
        
        return True
    except Exception as e:
        print(f"Failed to send notification to {ngo.organization_name}: {e}")
        return False

# AI/Weather removed: no weather data integration

def calculate_route_optimization(pickup_location, delivery_locations):
    """Calculate optimized route for multiple deliveries"""
    # Simple nearest neighbor algorithm for route optimization
    # In production, you might want to use Google Maps Directions API
    
    if not delivery_locations:
        return []
    
    unvisited = delivery_locations.copy()
    route = []
    current_location = pickup_location
    
    while unvisited:
        # Find nearest unvisited location
        nearest = min(unvisited, key=lambda loc: calculate_distance(
            current_location['lat'], current_location['lng'],
            loc['lat'], loc['lng']
        ))
        
        route.append(nearest)
        unvisited.remove(nearest)
        current_location = nearest
    
    return route

def check_food_expiry():
    """Background task to check and update expired food donations"""
    from .models import FoodDonation
    from django.utils import timezone
    
    # AI removed: use explicit expiration_date only
    expired_donations = FoodDonation.objects.filter(
        status='available',
        expiration_date__lt=timezone.now()
    )
    
    expired_count = expired_donations.update(status='expired')
    print(f"Marked {expired_count} donations as expired")
    
    return expired_count
