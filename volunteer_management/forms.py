from django import forms
from django.contrib.auth import get_user_model
from .models import Volunteer, VolunteerTask, TaskAssignment

class VolunteerProfileForm(forms.ModelForm):
    """Form for volunteer profile creation and editing"""
    
    skills = forms.MultipleChoiceField(
        choices=Volunteer.SKILL_CHOICES,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        required=False
    )
    
    availability = forms.MultipleChoiceField(
        choices=Volunteer.AVAILABILITY_CHOICES,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        required=False
    )
    
    class Meta:
        model = Volunteer
        fields = [
            'phone_number', 'address', 'latitude', 'longitude',
            'skills', 'availability', 'max_distance_km'
        ]
        widgets = {
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+1234567890'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Enter your full address'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any', 'placeholder': 'Latitude'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any', 'placeholder': 'Longitude'}),
            'max_distance_km': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'max': '100', 'step': '0.5', 'value': '25'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Set initial values for skills and availability if instance exists
        if self.instance and self.instance.pk:
            self.fields['skills'].initial = self.instance.skills or []
            self.fields['availability'].initial = self.instance.availability or []
        
        # Add location picker button
        self.fields['latitude'].widget.attrs.update({
            'class': 'form-control location-coord'
        })
        self.fields['longitude'].widget.attrs.update({
            'class': 'form-control location-coord'
        })
    
    def clean_latitude(self):
        lat = self.cleaned_data.get('latitude')
        if lat is not None and (lat < -90 or lat > 90):
            raise forms.ValidationError("Latitude must be between -90 and 90 degrees.")
        return lat
    
    def clean_longitude(self):
        lng = self.cleaned_data.get('longitude')
        if lng is not None and (lng < -180 or lng > 180):
            raise forms.ValidationError("Longitude must be between -180 and 180 degrees.")
        return lng
    
    def clean(self):
        cleaned_data = super().clean()
        lat = cleaned_data.get('latitude')
        lng = cleaned_data.get('longitude')
        max_distance = cleaned_data.get('max_distance_km')
        
        # Require both or neither coordinate
        if (lat is not None and lng is None) or (lat is None and lng is not None):
            raise forms.ValidationError({
                'latitude': "Both latitude and longitude are required.",
                'longitude': "Both latitude and longitude are required."
            })
            
        # Validate max_distance_km
        if max_distance is not None and max_distance < 1.0:
            raise forms.ValidationError({
                'max_distance_km': 'Ensure this value is greater than or equal to 1.0.'
            })
            
        return cleaned_data
    
    def save(self, commit=True):
        volunteer = super().save(commit=False)
        volunteer.skills = self.cleaned_data['skills']
        volunteer.availability = self.cleaned_data['availability']
        if commit:
            volunteer.save()
            self.save_m2m()
        return volunteer

class VolunteerTaskForm(forms.ModelForm):
    """Form for creating and editing volunteer tasks"""
    
    class Meta:
        model = VolunteerTask
        fields = [
            'title', 'description', 'task_type', 'priority', 'status',
            'pickup_latitude', 'pickup_longitude', 'delivery_latitude', 'delivery_longitude',
            'required_skills', 'estimated_duration_hours', 'max_volunteers_needed',
            'deadline', 'food_donation', 'beneficiary'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter task title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe the task requirements'}),
            'task_type': forms.Select(attrs={'class': 'form-select'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'pickup_latitude': forms.NumberInput(attrs={'class': 'form-control location-coord', 'step': 'any'}),
            'pickup_longitude': forms.NumberInput(attrs={'class': 'form-control location-coord', 'step': 'any'}),
            'delivery_latitude': forms.NumberInput(attrs={'class': 'form-control location-coord', 'step': 'any'}),
            'delivery_longitude': forms.NumberInput(attrs={'class': 'form-control location-coord', 'step': 'any'}),
            'required_skills': forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
            'estimated_duration_hours': forms.NumberInput(attrs={'class': 'form-control', 'min': '0.5', 'max': '24', 'step': '0.5'}),
            'max_volunteers_needed': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'max': '10'}),
            'deadline': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'food_donation': forms.Select(attrs={'class': 'form-select'}),
            'beneficiary': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['required_skills'].choices = Volunteer.SKILL_CHOICES
        
        # Make location fields readonly for manual input
        for field_name in ['pickup_latitude', 'pickup_longitude', 'delivery_latitude', 'delivery_longitude']:
            self.fields[field_name].widget.attrs.update({'readonly': 'readonly'})
        
        # Filter food donations to only available ones
        from donations.models import FoodDonation
        self.fields['food_donation'].queryset = FoodDonation.objects.filter(status='available')
        
        # Filter beneficiaries to only active ones
        from beneficiaries.models import Beneficiary
        self.fields['beneficiary'].queryset = Beneficiary.objects.filter(is_active=True)

class TaskAssignmentForm(forms.ModelForm):
    """Form for managing task assignments"""
    
    class Meta:
        model = TaskAssignment
        fields = ['notes']
        widgets = {
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Add any notes about this assignment'}),
        }

class ServiceZoneForm(forms.Form):
    """Form for creating service zones"""
    num_zones = forms.IntegerField(
        min_value=2,
        max_value=20,
        initial=5,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    
    def clean_num_zones(self):
        num_zones = self.cleaned_data['num_zones']
        from .models import Volunteer
        active_volunteers = Volunteer.objects.filter(is_active=True).count()
        
        if active_volunteers < num_zones:
            raise forms.ValidationError(
                f"Not enough active volunteers ({active_volunteers}) for {num_zones} zones. "
                f"Need at least {num_zones} volunteers."
            )
        
        return num_zones

class VolunteerSearchForm(forms.Form):
    """Form for searching and filtering volunteers"""
    skills = forms.MultipleChoiceField(
        choices=Volunteer.SKILL_CHOICES,
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'})
    )
    
    availability = forms.MultipleChoiceField(
        choices=Volunteer.AVAILABILITY_CHOICES,
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'})
    )
    
    max_distance = forms.DecimalField(
        min_value=1,
        max_value=100,
        required=False,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Max distance (km)'})
    )
    
    min_rating = forms.DecimalField(
        min_value=1,
        max_value=5,
        required=False,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Min rating'})
    )
    
    is_active = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

class TaskFilterForm(forms.Form):
    """Form for filtering tasks"""
    task_type = forms.ChoiceField(
        choices=[('', 'All Types')] + list(VolunteerTask.TASK_TYPE_CHOICES),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    priority = forms.ChoiceField(
        choices=[('', 'All Priorities')] + list(VolunteerTask.PRIORITY_CHOICES),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    status = forms.ChoiceField(
        choices=[('', 'All Statuses')] + list(VolunteerTask.STATUS_CHOICES),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    urgent_only = forms.BooleanField(
        required=False,
        initial=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
