from django import forms
from .models import DoctorProfile
from Admin.models import Facility, Department, Resource

class DoctorProfileEditForm(forms.ModelForm):
    class Meta:
        model = DoctorProfile
        fields = ['specialization', 'bio', 'room', 'facility', 'department', 'resource', 'profile_image']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
        }
        help_texts = {
            'profile_image': 'Upload a professional photo (optional)',
            'bio': 'Brief professional biography',
        }