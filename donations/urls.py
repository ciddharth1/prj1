from django.urls import path
from . import views

app_name = 'donations'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('add/', views.add_donation, name='add_donation'),
    path('<int:donation_id>/', views.donation_detail, name='donation_detail'),
    path('<int:donation_id>/edit/', views.edit_donation, name='edit_donation'),
    path('<int:donation_id>/delete/', views.delete_donation, name='delete_donation'),
    path('expire/<int:donation_id>/', views.expire_donation, name='expire_donation'),
]

