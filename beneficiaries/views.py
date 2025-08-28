from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Beneficiary
from .forms import BeneficiaryForm

@login_required
def beneficiary_list(request):
    beneficiaries = Beneficiary.objects.filter(is_active=True).order_by('-created_at')
    return render(request, 'beneficiaries/beneficiary_list.html', {'beneficiaries': beneficiaries})

@login_required
def add_beneficiary(request):
    if request.method == 'POST':
        form = BeneficiaryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Beneficiary added successfully!')
            return redirect('beneficiaries:beneficiary_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = BeneficiaryForm()
    
    return render(request, 'beneficiaries/add_beneficiary.html', {'form': form})

@login_required
def beneficiary_detail(request, beneficiary_id):
    beneficiary = get_object_or_404(Beneficiary, id=beneficiary_id)
    return render(request, 'beneficiaries/beneficiary_detail.html', {'beneficiary': beneficiary})

@login_required
def edit_beneficiary(request, beneficiary_id):
    beneficiary = get_object_or_404(Beneficiary, id=beneficiary_id)
    
    if request.method == 'POST':
        form = BeneficiaryForm(request.POST, instance=beneficiary)
        if form.is_valid():
            form.save()
            messages.success(request, 'Beneficiary updated successfully!')
            return redirect('beneficiaries:beneficiary_detail', beneficiary_id=beneficiary.id)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = BeneficiaryForm(instance=beneficiary)
    
    return render(request, 'beneficiaries/edit_beneficiary.html', {'form': form, 'beneficiary': beneficiary})

@login_required
def delete_beneficiary(request, beneficiary_id):
    beneficiary = get_object_or_404(Beneficiary, id=beneficiary_id)
    if request.method == 'POST':
        beneficiary.is_active = False
        beneficiary.save()
        messages.success(request, 'Beneficiary deactivated successfully!')
        return redirect('beneficiaries:beneficiary_list')
    
    return render(request, 'beneficiaries/delete_beneficiary.html', {'beneficiary': beneficiary})
