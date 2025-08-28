from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.utils import timezone
from .models import Volunteer, ServiceZone, VolunteerTask, TaskAssignment, Notification

@admin.register(Volunteer)
class VolunteerAdmin(admin.ModelAdmin):
    list_display = [
        'user_full_name', 'phone_number', 'skills_display', 'availability_display',
        'rating', 'reliability_score_display', 'total_tasks_completed', 'is_active', 'created_at'
    ]
    list_filter = [
        'is_active', 'rating', 'created_at'
    ]
    search_fields = [
        'user__username', 'user__first_name', 'user__last_name', 'user__email',
        'phone_number', 'address'
    ]
    readonly_fields = [
        'reliability_score_display', 'total_tasks_completed', 'response_time_avg',
        'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'phone_number', 'address')
        }),
        ('Location', {
            'fields': ('latitude', 'longitude', 'max_distance_km')
        }),
        ('Skills & Availability', {
            'fields': ('skills', 'availability')
        }),
        ('Performance Metrics', {
            'fields': ('rating', 'total_tasks_completed', 'response_time_avg', 'reliability_score_display')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def user_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username
    user_full_name.short_description = 'Volunteer Name'
    user_full_name.admin_order_field = 'user__first_name'
    
    def skills_display(self, obj):
        return ', '.join([skill[1] for skill in Volunteer.SKILL_CHOICES if skill[0] in obj.skills])
    skills_display.short_description = 'Skills'
    
    def availability_display(self, obj):
        return ', '.join([avail[1] for avail in Volunteer.AVAILABILITY_CHOICES if avail[0] in obj.availability])
    availability_display.short_description = 'Availability'
    
    def reliability_score_display(self, obj):
        try:
            score = obj.reliability_score
            if score is None:
                return format_html('<span style="color: gray;">N/A</span>')
            score = float(score)
            color = 'green' if score >= 0.7 else 'orange' if score >= 0.4 else 'red'
            return format_html('<span style="color: {0};">{1:.2f}</span>', color, score)
        except (ValueError, TypeError, AttributeError):
            return format_html('<span style="color: gray;">N/A</span>')
    reliability_score_display.short_description = 'Reliability Score'

@admin.register(ServiceZone)
class ServiceZoneAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'center_coordinates', 'radius_km', 'volunteer_count',
        'coverage_score_display', 'is_active', 'created_at'
    ]
    list_filter = ['is_active', 'created_at']
    search_fields = ['name']
    readonly_fields = ['coverage_score_display', 'created_at']
    filter_horizontal = ['volunteers']
    
    fieldsets = (
        ('Zone Information', {
            'fields': ('name', 'is_active')
        }),
        ('Location', {
            'fields': ('center_latitude', 'center_longitude', 'radius_km')
        }),
        ('Volunteers', {
            'fields': ('volunteers',)
        }),
        ('Metrics', {
            'fields': ('coverage_score_display',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def center_coordinates(self, obj):
        return "({}, {})".format(obj.center_latitude, obj.center_longitude)
    center_coordinates.short_description = 'Center Coordinates'
    
    def volunteer_count(self, obj):
        return obj.volunteers.filter(is_active=True).count()
    volunteer_count.short_description = 'Active Volunteers'
    
    def coverage_score_display(self, obj):
        try:
            score = obj.calculate_coverage_score()
            if score is None:
                return format_html('<span style="color: gray;">N/A</span>')
            score = float(score)
            color = 'green' if score >= 0.7 else 'orange' if score >= 0.4 else 'red'
            score_formatted = "{:.2f}".format(score)
            return format_html('<span style="color: {};">{}</span>', color, score_formatted)
        except (ValueError, TypeError, AttributeError):
            return format_html('<span style="color: gray;">N/A</span>')
    coverage_score_display.short_description = 'Coverage Score'

class TaskAssignmentInline(admin.TabularInline):
    model = TaskAssignment
    extra = 0
    readonly_fields = ['assigned_at', 'accepted_at', 'declined_at', 'started_at', 'completed_at']
    fields = ['volunteer', 'assigned_at', 'accepted_at', 'declined_at', 'started_at', 'completed_at', 'notes']

@admin.register(VolunteerTask)
class VolunteerTaskAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'task_type', 'priority', 'status', 'urgency_indicator',
        'volunteer_count', 'deadline', 'created_at'
    ]
    list_filter = [
        'task_type', 'priority', 'status', 'created_at', 'deadline'
    ]
    search_fields = ['title', 'description']
    readonly_fields = [
        'urgency_score_display', 'created_at', 'assigned_at', 'completed_at'
    ]
    inlines = [TaskAssignmentInline]
    
    fieldsets = (
        ('Task Information', {
            'fields': ('title', 'description', 'task_type', 'priority', 'status')
        }),
        ('Location', {
            'fields': (
                ('pickup_latitude', 'pickup_longitude'),
                ('delivery_latitude', 'delivery_longitude')
            )
        }),
        ('Requirements', {
            'fields': ('required_skills', 'estimated_duration_hours', 'max_volunteers_needed')
        }),
        ('Timing', {
            'fields': ('deadline',)
        }),
        ('Related Items', {
            'fields': ('food_donation', 'beneficiary')
        }),
        ('Metrics', {
            'fields': ('urgency_score_display',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'assigned_at', 'completed_at'),
            'classes': ('collapse',)
        }),
    )
    
    def urgency_indicator(self, obj):
        if obj.is_urgent:
            return format_html('<span style="color: red; font-weight: bold;">🚨 URGENT</span>')
        elif obj.priority == 'high':
            return format_html('<span style="color: orange; font-weight: bold;">⚠️ HIGH</span>')
        else:
            return format_html('<span style="color: green;">✓ Normal</span>')
    urgency_indicator.short_description = 'Urgency'
    
    def volunteer_count(self, obj):
        return obj.taskassignment_set.count()
    volunteer_count.short_description = 'Assigned Volunteers'
    
    def urgency_score_display(self, obj):
        try:
            score = obj.urgency_score
            if score is None:
                return format_html('<span style="color: gray;">N/A</span>')
            score = float(score)
            color = 'red' if score >= 0.8 else 'orange' if score >= 0.5 else 'green'
            return format_html('<span style="color: {0};">{1:.2f}</span>', color, score)
        except (ValueError, TypeError, AttributeError):
            return format_html('<span style="color: gray;">N/A</span>')
    urgency_score_display.short_description = 'Urgency Score'
    
    actions = ['mark_urgent', 'assign_ai_volunteers']
    
    def mark_urgent(self, request, queryset):
        updated = queryset.update(priority='urgent')
        self.message_user(request, f'{updated} tasks marked as urgent.')
    mark_urgent.short_description = "Mark selected tasks as urgent"
    
    def assign_ai_volunteers(self, request, queryset):
        from .models import VolunteerMatchingEngine
        updated = 0
        
        for task in queryset:
            if task.status == 'pending':
                best_volunteers = VolunteerMatchingEngine.find_best_volunteers(task)
                for volunteer in best_volunteers[:task.max_volunteers_needed]:
                    TaskAssignment.objects.get_or_create(task=task, volunteer=volunteer)
                task.status = 'assigned'
                task.save()
                updated += 1
        
        self.message_user(request, f'AI assigned volunteers to {updated} tasks.')
    assign_ai_volunteers.short_description = "Use AI to assign volunteers to selected tasks"

@admin.register(TaskAssignment)
class TaskAssignmentAdmin(admin.ModelAdmin):
    list_display = [
        'task_title', 'volunteer_name', 'status_display', 'response_time',
        'assigned_at', 'accepted_at', 'completed_at'
    ]
    list_filter = [
        'assigned_at', 'accepted_at', 'completed_at'
    ]
    search_fields = [
        'task__title', 'volunteer__user__username', 'volunteer__user__first_name'
    ]
    readonly_fields = [
        'assigned_at', 'accepted_at', 'declined_at', 'started_at', 'completed_at'
    ]
    
    fieldsets = (
        ('Assignment', {
            'fields': ('task', 'volunteer')
        }),
        ('Status Timeline', {
            'fields': ('assigned_at', 'accepted_at', 'declined_at', 'started_at', 'completed_at')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
    )
    
    def task_title(self, obj):
        return obj.task.title
    task_title.short_description = 'Task'
    task_title.admin_order_field = 'task__title'
    
    def volunteer_name(self, obj):
        return obj.volunteer.user.get_full_name() or obj.volunteer.user.username
    volunteer_name.short_description = 'Volunteer'
    volunteer_name.admin_order_field = 'volunteer__user__first_name'
    
    def status_display(self, obj):
        if obj.completed_at:
            return format_html('<span style="color: green;">✓ Completed</span>')
        elif obj.declined_at:
            return format_html('<span style="color: red;">✗ Declined</span>')
        elif obj.accepted_at:
            return format_html('<span style="color: blue;">→ Accepted</span>')
        else:
            return format_html('<span style="color: orange;">⏳ Pending</span>')
    status_display.short_description = 'Status'
    
    def response_time(self, obj):
        if obj.response_time_minutes:
            return f"{obj.response_time_minutes:.1f} min"
        return "N/A"
    response_time.short_description = 'Response Time'

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = [
        'volunteer_name', 'notification_type', 'title', 'is_read', 'sent_at'
    ]
    list_filter = [
        'notification_type', 'is_read', 'sent_at'
    ]
    search_fields = [
        'volunteer__user__username', 'title', 'message'
    ]
    readonly_fields = ['sent_at', 'read_at']
    
    fieldsets = (
        ('Notification', {
            'fields': ('volunteer', 'notification_type', 'title', 'message', 'task')
        }),
        ('Status', {
            'fields': ('is_read', 'sent_at', 'read_at')
        }),
    )
    
    def volunteer_name(self, obj):
        return obj.volunteer.user.get_full_name() or obj.volunteer.user.username
    volunteer_name.short_description = 'Volunteer'
    volunteer_name.admin_order_field = 'volunteer__user__first_name'
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    def mark_as_read(self, request, queryset):
        updated = queryset.update(is_read=True, read_at=timezone.now())
        self.message_user(request, f'{updated} notifications marked as read.')
    mark_as_read.short_description = "Mark selected notifications as read"
    
    def mark_as_unread(self, request, queryset):
        updated = queryset.update(is_read=False, read_at=None)
        self.message_user(request, f'{updated} notifications marked as unread.')
    mark_as_unread.short_description = "Mark selected notifications as unread"

# Customize admin site
admin.site.site_header = "FoodShare Volunteer Management"
admin.site.site_title = "FoodShare Admin"
admin.site.index_title = "Welcome to FoodShare Volunteer Management"
