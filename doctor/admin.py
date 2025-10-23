from django.contrib import admin
from .models import DoctorProfile, Prescription

@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ("user","specialization","room")


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ("patient_name","doctor","amount","created_at")
