from django.urls import path
from . import views

app_name = 'ngos'

urlpatterns = [
    # Main NGO views
    path('', views.ngo_dashboard, name='ngo_dashboard'),
    path('profile/', views.ngo_profile, name='ngo_profile'),
    
    # Connection management
    path('connect/<int:donation_id>/<int:beneficiary_id>/', views.connect_donation, name='connect_donation'),
    path('connection/<int:connection_id>/update/', views.update_connection_status, name='update_connection_status'),
    
    # Delivery tracking
    path('delivery/<int:tracking_id>/', views.delivery_tracking, name='delivery_tracking'),
    
    # API endpoints
    path('api/map-data/', views.ngo_map_data, name='ngo_map_data'),
    path('api/ngo-map-data/', views.ngo_map_data, name='ngo_map_data_alt'),
    path('api/unavailable-food/', views.unavailable_food_data, name='unavailable_food_data'),
    path('api/active-deliveries/', views.active_deliveries_data, name='active_deliveries_data'),
    path('api/delivery/<int:delivery_id>/location/', views.update_delivery_location, name='update_delivery_location'),
    path('api/connection/<int:connection_id>/track/', views.create_delivery_tracking, name='create_delivery_tracking'),
]

