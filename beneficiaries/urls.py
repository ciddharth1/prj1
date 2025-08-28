from django.urls import path
from . import views

app_name = 'beneficiaries'

urlpatterns = [
    path('', views.beneficiary_list, name='beneficiary_list'),
    path('add/', views.add_beneficiary, name='add_beneficiary'),
    path('<int:beneficiary_id>/', views.beneficiary_detail, name='beneficiary_detail'),
    path('<int:beneficiary_id>/edit/', views.edit_beneficiary, name='edit_beneficiary'),
    path('<int:beneficiary_id>/delete/', views.delete_beneficiary, name='delete_beneficiary'),
]

