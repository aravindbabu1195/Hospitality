from django import forms
from .models import PatientProfile

class PatientProfileEditForm(forms.ModelForm):
    class Meta:
        model = PatientProfile
        fields = ['phone', 'address', 'date_of_birth', 'insurance_number']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }