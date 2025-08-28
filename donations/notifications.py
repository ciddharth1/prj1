"""
Real-time notification system for food distribution platform
"""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone
from .models import FoodDonation, Connection
from ngos.models import NGOProfile


class NotificationConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for real-time notifications"""
    
    async def connect(self):
        self.user = self.scope["user"]
        if self.user.is_authenticated:
            # Join user-specific group
            self.group_name = f"user_{self.user.id}"
            await self.channel_layer.group_add(
                self.group_name,
                self.channel_name
            )
            await self.accept()
        else:
            await self.close()
    
    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name
            )
    
    async def receive(self, text_data):
        """Handle incoming WebSocket messages"""
        try:
            data = json.loads(text_data)
            message_type = data.get('type')
            
            if message_type == 'location_update':
                await self.handle_location_update(data)
            elif message_type == 'delivery_status_update':
                await self.handle_delivery_status_update(data)
        except json.JSONDecodeError:
            pass
    
    async def handle_location_update(self, data):
        """Handle real-time location updates from delivery agents"""
        if self.user.is_ngo:
            latitude = data.get('latitude')
            longitude = data.get('longitude')
            delivery_id = data.get('delivery_id')
            
            if latitude and longitude and delivery_id:
                await self.update_delivery_location(delivery_id, latitude, longitude)
    
    async def handle_delivery_status_update(self, data):
        """Handle delivery status updates"""
        delivery_id = data.get('delivery_id')
        status = data.get('status')
        
        if delivery_id and status:
            await self.update_delivery_status(delivery_id, status)
    
    @database_sync_to_async
    def update_delivery_location(self, delivery_id, latitude, longitude):
        """Update delivery location in database"""
        try:
            from ngos.models import DeliveryTracking
            delivery = DeliveryTracking.objects.get(id=delivery_id, ngo__user=self.user)
            delivery.update_location(latitude, longitude)
            return True
        except DeliveryTracking.DoesNotExist:
            return False
    
    @database_sync_to_async
    def update_delivery_status(self, delivery_id, status):
        """Update delivery status in database"""
        try:
            from ngos.models import DeliveryTracking
            delivery = DeliveryTracking.objects.get(id=delivery_id, ngo__user=self.user)
            delivery.status = status
            if status == 'delivered':
                delivery.delivered_at = timezone.now()
            elif status == 'picked_up':
                delivery.picked_up_at = timezone.now()
            delivery.save()
            return True
        except DeliveryTracking.DoesNotExist:
            return False
    
    # Notification message handlers
    async def new_donation_notification(self, event):
        """Send new donation notification"""
        await self.send(text_data=json.dumps({
            'type': 'new_donation',
            'message': event['message'],
            'donation_id': event['donation_id'],
            'timestamp': event['timestamp']
        }))
    
    async def delivery_update_notification(self, event):
        """Send delivery update notification"""
        await self.send(text_data=json.dumps({
            'type': 'delivery_update',
            'message': event['message'],
            'delivery_id': event['delivery_id'],
            'status': event['status'],
            'timestamp': event['timestamp']
        }))
    
    async def location_update_notification(self, event):
        """Send location update notification"""
        await self.send(text_data=json.dumps({
            'type': 'location_update',
            'delivery_id': event['delivery_id'],
            'latitude': event['latitude'],
            'longitude': event['longitude'],
            'timestamp': event['timestamp']
        }))


class NotificationService:
    """Service for sending various types of notifications"""
    
    @staticmethod
    def send_ngo_notification(ngo: NGOProfile, donation: FoodDonation, ai_score_data: dict = None):
        """Send notification to NGO about new food donation"""
        
        # Email notification
        subject = f"New Food Donation Available - {donation.title}"
        
        context = {
            'ngo': ngo,
            'donation': donation,
            'ai_score_data': ai_score_data,
            'pickup_url': f"{settings.SITE_URL}/ngos/pickup/{donation.id}/"
        }
        
        html_message = render_to_string('emails/ngo_donation_notification.html', context)
        plain_message = render_to_string('emails/ngo_donation_notification.txt', context)
        
        try:
            send_mail(
                subject=subject,
                message=plain_message,
                html_message=html_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[ngo.email],
                fail_silently=False,
            )
        except Exception as e:
            print(f"Failed to send email to {ngo.email}: {e}")
        
        # Real-time WebSocket notification
        from channels.layers import get_channel_layer
        from asgiref.sync import async_to_sync
        
        channel_layer = get_channel_layer()
        if channel_layer:
            async_to_sync(channel_layer.group_send)(
                f"user_{ngo.user.id}",
                {
                    'type': 'new_donation_notification',
                    'message': f"New {donation.category} food donation available: {donation.title}",
                    'donation_id': donation.id,
                    'timestamp': timezone.now().isoformat()
                }
            )
    
    @staticmethod
    def send_delivery_update(delivery_tracking, status_message: str):
        """Send delivery status update to relevant parties"""
        from channels.layers import get_channel_layer
        from asgiref.sync import async_to_sync
        
        channel_layer = get_channel_layer()
        if not channel_layer:
            return
        
        # Notify donor
        if delivery_tracking.food_donation.donor:
            async_to_sync(channel_layer.group_send)(
                f"user_{delivery_tracking.food_donation.donor.id}",
                {
                    'type': 'delivery_update_notification',
                    'message': status_message,
                    'delivery_id': delivery_tracking.id,
                    'status': delivery_tracking.status,
                    'timestamp': timezone.now().isoformat()
                }
            )
        
        # Notify NGO
        async_to_sync(channel_layer.group_send)(
            f"user_{delivery_tracking.ngo.user.id}",
            {
                'type': 'delivery_update_notification',
                'message': status_message,
                'delivery_id': delivery_tracking.id,
                'status': delivery_tracking.status,
                'timestamp': timezone.now().isoformat()
            }
        )
    
    @staticmethod
    def send_location_update(delivery_tracking, latitude: float, longitude: float):
        """Send real-time location update"""
        from channels.layers import get_channel_layer
        from asgiref.sync import async_to_sync
        
        channel_layer = get_channel_layer()
        if not channel_layer:
            return
        
        # Notify donor about delivery agent location
        if delivery_tracking.food_donation.donor:
            async_to_sync(channel_layer.group_send)(
                f"user_{delivery_tracking.food_donation.donor.id}",
                {
                    'type': 'location_update_notification',
                    'delivery_id': delivery_tracking.id,
                    'latitude': latitude,
                    'longitude': longitude,
                    'timestamp': timezone.now().isoformat()
                }
            )
    
    @staticmethod
    def send_expiry_warning(donation: FoodDonation, hours_remaining: int):
        """Send warning about food expiring soon"""
        subject = f"Food Donation Expiring Soon - {donation.title}"
        
        context = {
            'donation': donation,
            'hours_remaining': hours_remaining,
            'dashboard_url': f"{settings.SITE_URL}/donations/dashboard/"
        }
        
        html_message = render_to_string('emails/expiry_warning.html', context)
        plain_message = render_to_string('emails/expiry_warning.txt', context)
        
        try:
            send_mail(
                subject=subject,
                message=plain_message,
                html_message=html_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[donation.donor.email],
                fail_silently=False,
            )
        except Exception as e:
            print(f"Failed to send expiry warning to {donation.donor.email}: {e}")
    
    @staticmethod
    def send_connection_confirmation(connection: Connection):
        """Send confirmation when NGO connects donation to beneficiary"""
        # Notify donor
        subject = f"Your Food Donation Has Been Connected - {connection.food_donation.title}"
        
        context = {
            'connection': connection,
            'tracking_url': f"{settings.SITE_URL}/donations/track/{connection.id}/"
        }
        
        html_message = render_to_string('emails/connection_confirmation.html', context)
        plain_message = render_to_string('emails/connection_confirmation.txt', context)
        
        try:
            send_mail(
                subject=subject,
                message=plain_message,
                html_message=html_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[connection.food_donation.donor.email],
                fail_silently=False,
            )
        except Exception as e:
            print(f"Failed to send connection confirmation: {e}")


# Utility functions for sending notifications
def send_ngo_notification(ngo: NGOProfile, donation: FoodDonation, ai_score_data: dict = None):
    """Convenience function to send NGO notification"""
    NotificationService.send_ngo_notification(ngo, donation, ai_score_data)

def send_delivery_update(delivery_tracking, status_message: str):
    """Convenience function to send delivery update"""
    NotificationService.send_delivery_update(delivery_tracking, status_message)

def send_location_update(delivery_tracking, latitude: float, longitude: float):
    """Convenience function to send location update"""
    NotificationService.send_location_update(delivery_tracking, latitude, longitude)
