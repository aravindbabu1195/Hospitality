from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User
from patient.models import PatientProfile
from Admin.models import Facility, Department, Resource
import uuid

class PatientRegistrationForm(UserCreationForm):
    phone = forms.CharField(
        max_length=20, 
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your phone number'})
    )
    address = forms.CharField(
        widget=forms.Textarea(attrs={'placeholder': 'Enter your address', 'rows': 3}), 
        required=False
    )
    date_of_birth = forms.DateField(
        required=False, 
        widget=forms.DateInput(attrs={"type": "date", "placeholder": "Select your date of birth"})
    )

    class Meta:
        model = User
        fields = ["username","email","phone","address","date_of_birth"]
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Choose a username'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Enter your email address'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'placeholder': 'Create a password'})
        self.fields['password2'].widget.attrs.update({'placeholder': 'Confirm your password'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_patient = True
        # ensure email is preserved from cleaned_data
        user.email = self.cleaned_data.get("email", "")
        if commit:
            user.save()
            insurance_number = f"INS-{uuid.uuid4().hex[:10].upper()}"
            PatientProfile.objects.get_or_create(
                user=user,
                defaults={
                    "phone": self.cleaned_data.get("phone", ""),
                    "address": self.cleaned_data.get("address", ""),
                    "date_of_birth": self.cleaned_data.get("date_of_birth", None),
                    "insurance_number": insurance_number,
                },
            )
        return user

class DoctorRegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["username","email"]
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Choose a username'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Enter your email address'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'placeholder': 'Create a password'})
        self.fields['password2'].widget.attrs.update({'placeholder': 'Confirm your password'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_doctor = True
        # ensure email preserved
        user.email = self.cleaned_data.get("email", "")
        if commit:
            user.save()
        return user

class DoctorProfileExtraForm(forms.Form):
    specialization = forms.CharField(
        max_length=128,
        widget=forms.TextInput(attrs={'placeholder': 'e.g., Cardiology, Pediatrics, General Medicine'})
    )
    bio = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4, 'placeholder': 'Brief description of your professional background and experience'}), 
        required=False, 
        help_text="Brief professional biography"
    )
    room = forms.CharField(
        max_length=32, 
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'e.g., Room 101, OPD-A'})
    )
    facility = forms.ModelChoiceField(
        queryset=Facility.objects.all(), 
        required=False,
        empty_label="Select a facility"
    )
    department = forms.ModelChoiceField(
        queryset=Department.objects.all(), 
        required=False,
        empty_label="Select a department"
    )
    resource = forms.ModelChoiceField(
        queryset=Resource.objects.all(), 
        required=False,
        empty_label="Select a resource"
    )
    profile_image = forms.ImageField(required=False, help_text="Upload a professional photo (optional)")


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'placeholder': 'Enter your username ',
            'class': 'form-control form-control-lg'
        })
        self.fields['password'].widget.attrs.update({
            'placeholder': 'Enter your password',
            'class': 'form-control form-control-lg'
        })

