from django.db import models
from django.conf import settings
from Admin.models import Facility, Department, Resource


class DoctorProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    specialization = models.CharField(max_length=128)
    bio = models.TextField(blank=True)
    room = models.CharField(max_length=32, blank=True)
    facility = models.ForeignKey(Facility, on_delete=models.SET_NULL, null=True, blank=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    resource = models.ForeignKey(Resource, on_delete=models.SET_NULL, null=True, blank=True)
    profile_image = models.ImageField(upload_to='doctor_profiles/', blank=True, null=True, help_text="Upload a professional photo")

    def __str__(self):
        return f"Dr. {self.user.get_full_name() or self.user.username}"


class Prescription(models.Model):
    patient_name = models.CharField(max_length=128)
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE)
    medication = models.TextField()
    instructions = models.TextField(blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    voided = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Rx {self.patient_name} - {self.doctor}"

