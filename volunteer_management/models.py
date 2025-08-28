from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Q
from datetime import datetime, timedelta

class Volunteer(models.Model):
    SKILL_CHOICES = [
        ('driver', 'Driver'),
        ('packer', 'Food Packer'),
        ('deliverer', 'Food Deliverer'),
        ('coordinator', 'Event Coordinator'),
        ('cook', 'Cook'),
        ('admin', 'Administrative'),
    ]
    
    AVAILABILITY_CHOICES = [
        ('weekday_morning', 'Weekday Morning (6AM-12PM)'),
        ('weekday_afternoon', 'Weekday Afternoon (12PM-6PM)'),
        ('weekday_evening', 'Weekday Evening (6PM-12AM)'),
        ('weekend_morning', 'Weekend Morning (6AM-12PM)'),
        ('weekend_afternoon', 'Weekend Afternoon (12PM-6PM)'),
        ('weekend_evening', 'Weekend Evening (6PM-12AM)'),
        ('flexible', 'Flexible'),
    ]
    
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='volunteer_profile')
    phone_number = models.CharField(max_length=15)
    address = models.TextField()
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    skills = models.JSONField(default=list)  # List of skill choices
    availability = models.JSONField(default=list)  # List of availability choices
    max_distance_km = models.DecimalField(max_digits=5, decimal_places=2, default=25.0)
    is_active = models.BooleanField(default=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=5.0, 
                                validators=[MinValueValidator(1.0), MaxValueValidator(5.0)])
    total_tasks_completed = models.IntegerField(default=0)
    response_time_avg = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)  # in minutes
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {', '.join(self.skills[:2])}"
    
    class Meta:
        verbose_name = "Volunteer"
        verbose_name_plural = "Volunteers"
    
    @property
    def reliability_score(self):
        """Calculate reliability score based on completion rate and response time"""
        try:
            if self.total_tasks_completed == 0:
                return 0.5
            
            completion_rate = min(float(self.total_tasks_completed) / 10.0, 1.0)
            response_score = max(1.0 - (float(self.response_time_avg or 0) / 60.0), 0.0)
            
            return (completion_rate * 0.7) + (response_score * 0.3)
        except (ValueError, TypeError):
            return 0.5

class ServiceZone(models.Model):
    name = models.CharField(max_length=100)
    center_latitude = models.DecimalField(max_digits=9, decimal_places=6)
    center_longitude = models.DecimalField(max_digits=9, decimal_places=6)
    radius_km = models.DecimalField(max_digits=5, decimal_places=2)
    volunteers = models.ManyToManyField(Volunteer, related_name='service_zones')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} (Radius: {self.radius_km}km)"
    
    def get_volunteers_in_zone(self):
        """Get all active volunteers within this zone"""
        return self.volunteers.filter(is_active=True)
    
    def calculate_coverage_score(self):
        """Calculate zone coverage based on volunteer density and skills"""
        volunteers = self.get_volunteers_in_zone()
        if not volunteers:
            return 0.0
        
        try:
            # Calculate coverage based on volunteer count, skills diversity, and reliability
            skill_diversity = len(set([skill for v in volunteers for skill in v.skills if v.skills]))
            
            # Safely calculate average reliability
            reliability_scores = []
            for v in volunteers:
                try:
                    score = v.reliability_score
                    if score is not None:
                        reliability_scores.append(float(score))
                except (ValueError, TypeError, AttributeError):
                    reliability_scores.append(0.5)  # Default score
            
            avg_reliability = sum(reliability_scores) / len(reliability_scores) if reliability_scores else 0.5
            
            return min((len(volunteers) * 0.4) + (skill_diversity * 0.3) + (avg_reliability * 0.3), 1.0)
        except (ValueError, TypeError, AttributeError):
            return 0.0

class VolunteerTask(models.Model):
    TASK_TYPE_CHOICES = [
        ('pickup', 'Food Pickup'),
        ('delivery', 'Food Delivery'),
        ('packing', 'Food Packing'),
        ('coordination', 'Event Coordination'),
        ('cooking', 'Food Preparation'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending Assignment'),
        ('assigned', 'Assigned to Volunteer'),
        ('accepted', 'Accepted by Volunteer'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    task_type = models.CharField(max_length=20, choices=TASK_TYPE_CHOICES)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Location details
    pickup_latitude = models.DecimalField(max_digits=9, decimal_places=6)
    pickup_longitude = models.DecimalField(max_digits=9, decimal_places=6)
    delivery_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    delivery_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Task requirements
    required_skills = models.JSONField(default=list)
    estimated_duration_hours = models.DecimalField(max_digits=4, decimal_places=2)
    max_volunteers_needed = models.IntegerField(default=1)
    
    # Timing
    deadline = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    assigned_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Related models
    food_donation = models.ForeignKey('donations.FoodDonation', on_delete=models.CASCADE, null=True, blank=True)
    beneficiary = models.ForeignKey('beneficiaries.Beneficiary', on_delete=models.CASCADE, null=True, blank=True)
    
    def __str__(self):
        return f"{self.title} - {self.get_status_display()}"
    
    @property
    def is_urgent(self):
        """Check if task is urgent based on deadline and priority"""
        try:
            from django.utils import timezone
            # Ensure both datetimes are timezone-aware
            deadline = self.deadline
            if deadline.tzinfo is None:
                deadline = timezone.make_aware(deadline)
            
            now = timezone.now()
            time_until_deadline = deadline - now
            
            return (self.priority == 'urgent' or 
                    (self.priority == 'high' and time_until_deadline < timedelta(hours=2)) or
                    time_until_deadline < timedelta(hours=1))
        except (ValueError, TypeError, AttributeError):
            return False
    
    @property
    def urgency_score(self):
        """Calculate urgency score (0-1) based on deadline and priority"""
        try:
            from django.utils import timezone
            # Ensure both datetimes are timezone-aware
            deadline = self.deadline
            if deadline.tzinfo is None:
                deadline = timezone.make_aware(deadline)
            
            now = timezone.now()
            time_until_deadline = deadline - now
            hours_until_deadline = time_until_deadline.total_seconds() / 3600
            
            # Base score from priority
            priority_scores = {'low': 0.1, 'medium': 0.3, 'high': 0.6, 'urgent': 0.9}
            base_score = priority_scores.get(self.priority, 0.3)
            
            # Time urgency (exponential decay)
            time_urgency = max(0, 1 - (hours_until_deadline / 24))  # 24 hours = max urgency
            
            return min(base_score + (time_urgency * 0.4), 1.0)
        except (ValueError, TypeError, AttributeError):
            return 0.5

class TaskAssignment(models.Model):
    task = models.ForeignKey(VolunteerTask, on_delete=models.CASCADE)
    volunteer = models.ForeignKey(Volunteer, on_delete=models.CASCADE)
    assigned_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    declined_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['task', 'volunteer']
    
    def __str__(self):
        return f"{self.volunteer.user.get_full_name()} - {self.task.title}"
    
    @property
    def response_time_minutes(self):
        """Calculate response time in minutes"""
        if self.accepted_at and self.assigned_at:
            return (self.accepted_at - self.assigned_at).total_seconds() / 60
        return None

class Notification(models.Model):
    NOTIFICATION_TYPE_CHOICES = [
        ('task_assignment', 'Task Assignment'),
        ('task_reminder', 'Task Reminder'),
        ('task_update', 'Task Update'),
        ('zone_alert', 'Zone Coverage Alert'),
        ('volunteer_request', 'Volunteer Request'),
    ]
    
    volunteer = models.ForeignKey(Volunteer, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPE_CHOICES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    task = models.ForeignKey(VolunteerTask, on_delete=models.CASCADE, null=True, blank=True)
    is_read = models.BooleanField(default=False)
    sent_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.volunteer.user.get_full_name()} - {self.title}"

# AI/ML Helper Functions
class VolunteerMatchingEngine:
    """AI-powered volunteer matching engine using geospatial clustering and ML"""
    
    @staticmethod
    def create_service_zones(volunteers, num_zones=5):
        """Create service zones using K-means clustering"""
        try:
            import numpy as np
            from sklearn.cluster import KMeans
        except ImportError:
            # Fallback if ML libraries not available
            return []
        
        if len(volunteers) < num_zones:
            num_zones = len(volunteers)
        
        # Extract coordinates
        coordinates = np.array([
            [float(v.latitude), float(v.longitude)] 
            for v in volunteers if v.is_active
        ])
        
        if len(coordinates) == 0:
            return []
        
        # Apply K-means clustering
        kmeans = KMeans(n_clusters=num_zones, random_state=42)
        cluster_labels = kmeans.fit_predict(coordinates)
        
        # Create service zones
        zones = []
        for i in range(num_zones):
            cluster_coords = coordinates[cluster_labels == i]
            if len(cluster_coords) > 0:
                center_lat = np.mean(cluster_coords[:, 0])
                center_lng = np.mean(cluster_coords[:, 1])
                
                # Calculate radius based on cluster spread
                distances = np.sqrt(np.sum((cluster_coords - [center_lat, center_lng])**2, axis=1))
                radius = np.max(distances) * 111  # Convert degrees to km (approximate)
                
                zone = ServiceZone(
                    name=f"Zone {i+1}",
                    center_latitude=center_lat,
                    center_longitude=center_lng,
                    radius_km=radius
                )
                zones.append(zone)
        
        return zones
    
    @staticmethod
    def find_best_volunteers(task, max_candidates=5):
        """Find best volunteers for a task using ML scoring"""
        # Get volunteers within reasonable distance
        nearby_volunteers = Volunteer.objects.filter(
            is_active=True,
            max_distance_km__gte=task.estimated_duration_hours * 10  # Rough distance estimate
        )
        
        # Score volunteers based on multiple factors
        scored_volunteers = []
        for volunteer in nearby_volunteers:
            score = VolunteerMatchingEngine._calculate_volunteer_score(volunteer, task)
            scored_volunteers.append((volunteer, score))
        
        # Sort by score and return top candidates
        scored_volunteers.sort(key=lambda x: x[1], reverse=True)
        return [v[0] for v in scored_volunteers[:max_candidates]]
    
    @staticmethod
    def _calculate_volunteer_score(volunteer, task):
        """Calculate volunteer-task matching score (0-1)"""
        # Skill match (40% weight)
        if not task.required_skills:
            skill_match = 0.5
        else:
            skill_match = len(set(volunteer.skills) & set(task.required_skills)) / len(task.required_skills)
        
        # Distance score (25% weight) - closer is better
        distance_km = float(volunteer.max_distance_km)
        distance_score = max(0.0, 1.0 - (distance_km / 50.0))
        
        # Reliability score (20% weight)
        reliability_score = float(volunteer.reliability_score)
        
        # Availability match (15% weight) - simplified for now
        availability_score = 0.5  # Placeholder
        
        # Calculate weighted score
        total_score = (skill_match * 0.4) + (distance_score * 0.25) + (reliability_score * 0.2) + (availability_score * 0.15)
        
        return min(total_score, 1.0)
