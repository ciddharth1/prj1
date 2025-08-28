import re
from django.utils.timezone import datetime
from django.http import HttpResponse
from django.shortcuts import render
from django.shortcuts import redirect
from hello.forms import LogMessageForm
from hello.models import LogMessage
from django.views.generic import ListView
from django.contrib.auth.decorators import login_required
from donations.models import FoodDonation, Connection
from beneficiaries.models import Beneficiary
from ngos.models import NGOProfile
from django.db.models import Count, Sum
from django.utils import timezone


class HomeListView(ListView):
    """Renders the home page, with a list of all messages."""
    model = LogMessage

    def get_context_data(self, **kwargs):
        context = super(HomeListView, self).get_context_data(**kwargs)
        return context

def home(request):
    """Homepage view with impact statistics"""
    # Calculate impact statistics
    total_donations = FoodDonation.objects.filter(status='available').count()
    total_meals_served = Connection.objects.filter(status='delivered').count()
    total_food_waste_prevented = FoodDonation.objects.filter(status__in=['connected', 'delivered']).count()
    total_beneficiaries = Beneficiary.objects.filter(is_active=True).count()
    
    context = {
        'total_donations': total_donations,
        'total_meals_served': total_meals_served,
        'total_food_waste_prevented': total_food_waste_prevented,
        'total_beneficiaries': total_beneficiaries,
    }
    return render(request, 'hello/home.html', context)

def donate_money(request):
    """Money donation page"""
    return render(request, 'hello/donate_money.html')

def about(request):
    """About page"""
    return render(request, 'hello/about.html')

def log_message(request):
    """Log a message (simplified)"""
    return render(request, 'hello/log_message.html')
