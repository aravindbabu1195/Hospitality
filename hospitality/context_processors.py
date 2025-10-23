from django.utils import timezone
from doctor.models import DoctorProfile
from patient.models import PatientProfile, Appointment

def navbar_context(request):
    """Context processor to provide navbar data including notifications"""
    context = {}
    
    if request.user.is_authenticated:
        # Get user profile and notifications
        if hasattr(request.user, 'is_doctor') and request.user.is_doctor:
            try:
                # Use only() to specify exactly which fields to fetch, avoiding profile_image
                doctor_profile = DoctorProfile.objects.only(
                    'id', 'user_id', 'specialization', 'bio', 'room', 
                    'facility_id', 'department_id', 'resource_id'
                ).get(user=request.user)
                
                start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
                end = start + timezone.timedelta(days=1)
                
                # Doctor notifications - use select_related to avoid field issues
                context.update({
                    'pending_appointments': Appointment.objects.filter(
                        doctor=doctor_profile,
                        scheduled_for__gte=start,
                        scheduled_for__lt=end,
                        cancelled=False,
                        completed=False,
                        accepted=False,
                    ).count(),
                    'total_patients': PatientProfile.objects.filter(
                        appointments__doctor=doctor_profile,
                    ).distinct().count(),
                    'user_profile': doctor_profile,
                })
            except DoctorProfile.DoesNotExist:
                pass
                
        elif hasattr(request.user, 'is_patient') and request.user.is_patient:
            try:
                patient_profile = PatientProfile.objects.get(user=request.user)
                
                # Patient notifications
                context.update({
                    'upcoming_appointments': Appointment.objects.filter(
                        patient=patient_profile,
                        scheduled_for__gte=timezone.now(),
                        cancelled=False,
                        completed=False,
                    ).count(),
                    'pending_appointments': Appointment.objects.filter(
                        patient=patient_profile,
                        cancelled=False,
                        completed=False,
                        accepted=False,
                    ).count(),
                    'user_profile': patient_profile,
                })
            except PatientProfile.DoesNotExist:
                pass
    
    return context
