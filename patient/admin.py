from django.contrib import admin
from .models import PatientProfile, MedicalRecord, Appointment

@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ("user","phone","insurance_number")


@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    list_display = ("patient","diagnosis","created_at")


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("patient","doctor","scheduled_for","cancelled")
    list_filter = ("cancelled",)
