from django import forms
from .models import Beneficiary

class BeneficiaryForm(forms.ModelForm):
    class Meta:
        model = Beneficiary
        fields = ['name', 'contact_person', 'phone_number', 'address', 
                 'latitude', 'longitude', 'number_of_dependents', 'dietary_preference']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_person': forms.TextInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001'}),
            'number_of_dependents': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'dietary_preference': forms.Select(attrs={'class': 'form-control'}),
        }




