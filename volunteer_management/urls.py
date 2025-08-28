from django.urls import path
from . import views

app_name = 'volunteer_management'

urlpatterns = [
    # Main volunteer page
    path('', views.volunteer_dashboard, name='volunteer_list'),
    
    # Volunteer Dashboard
    path('dashboard/', views.volunteer_dashboard, name='volunteer_dashboard'),
    path('profile/', views.volunteer_profile, name='volunteer_profile'),
    
    # Admin Views
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('task-management/', views.task_management, name='task_management'),
    path('create-task/', views.create_task, name='create_task'),
    path('create-service-zones/', views.create_service_zones, name='create_service_zones'),
    
    # Task Management
    path('accept-task/<int:assignment_id>/', views.accept_task, name='accept_task'),
    path('decline-task/<int:assignment_id>/', views.decline_task, name='decline_task'),
    path('update-task-status/<int:assignment_id>/', views.update_task_status, name='update_task_status'),
    
    # Notifications
    path('mark-notification-read/<int:notification_id>/', views.mark_notification_read, name='mark_notification_read'),
    
    # API Endpoints
    path('api/volunteer-locations/', views.volunteer_locations_api, name='api_volunteer_locations'),
    path('api/task-locations/', views.api_task_locations, name='api_task_locations'),
    path('api/service-zones/', views.api_service_zones, name='api_service_zones'),
    path('api/assign-task/', views.api_assign_task, name='api_assign_task'),
    path('api/update-task-status/<int:task_id>/', views.api_update_task_status, name='api_update_task_status'),
]








