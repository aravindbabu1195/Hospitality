from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, get_object_or_404
from django.utils import timezone
from django.http import JsonResponse
from .models import DoctorProfile, Prescription
from patient.models import Appointment, PatientProfile, MedicalRecord
from django.shortcuts import redirect
from .forms import DoctorProfileEditForm


@login_required
@user_passes_test(lambda u: getattr(u, 'is_doctor', False))
def dashboard(request):
    doctor_profile, _ = DoctorProfile.objects.get_or_create(user=request.user, defaults={"specialization": "General"})
    start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timezone.timedelta(days=1)
    todays_pending = Appointment.objects.filter(
        doctor=doctor_profile,
        scheduled_for__gte=start,
        scheduled_for__lt=end,
        cancelled=False,
        completed=False,
        accepted=False,
    ).count()
    todays_accepted = Appointment.objects.filter(doctor=doctor_profile, scheduled_for__gte=start, scheduled_for__lt=end, accepted=True).count()
    todays_completed = Appointment.objects.filter(doctor=doctor_profile, scheduled_for__gte=start, scheduled_for__lt=end, completed=True).count()
    todays_cancelled = Appointment.objects.filter(doctor=doctor_profile, scheduled_for__gte=start, scheduled_for__lt=end, cancelled=True).count()
    patients_count = (
        PatientProfile.objects.filter(
            appointments__doctor=doctor_profile,
        )
        .distinct()
        .count()
    )
    rx_count = Prescription.objects.filter(doctor=doctor_profile).count()
    return render(request, "doctor/dashboard.html", {"today_count": todays_pending, "accepted_count": todays_accepted, "completed_count": todays_completed, "cancelled_count": todays_cancelled, "patients_count": patients_count, "rx_count": rx_count})


@login_required
@user_passes_test(lambda u: getattr(u, 'is_doctor', False))
def dashboard_stats(request):
    doctor_profile, _ = DoctorProfile.objects.get_or_create(user=request.user, defaults={"specialization": "General"})
    start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timezone.timedelta(days=1)
    data = {
        "today_count": Appointment.objects.filter(
            doctor=doctor_profile,
            scheduled_for__gte=start,
            scheduled_for__lt=end,
            cancelled=False,
            completed=False,
            accepted=False,
        ).count(),
        "accepted_count": Appointment.objects.filter(doctor=doctor_profile, scheduled_for__gte=start, scheduled_for__lt=end, accepted=True).count(),
        "completed_count": Appointment.objects.filter(doctor=doctor_profile, scheduled_for__gte=start, scheduled_for__lt=end, completed=True).count(),
        "cancelled_count": Appointment.objects.filter(doctor=doctor_profile, scheduled_for__gte=start, scheduled_for__lt=end, cancelled=True).count(),
        "patients_count": PatientProfile.objects.filter(appointments__doctor=doctor_profile).distinct().count(),
        "rx_count": Prescription.objects.filter(doctor=doctor_profile).count(),
    }
    return JsonResponse(data)


@login_required
@user_passes_test(lambda u: getattr(u, 'is_doctor', False))
def schedule(request):
    doctor_profile, _ = DoctorProfile.objects.get_or_create(user=request.user, defaults={"specialization": "General"})
    items = Appointment.objects.filter(doctor=doctor_profile).select_related("patient", "patient__user").all()
    return render(request, "doctor/schedule.html", {"appointments": items})


@login_required
@user_passes_test(lambda u: getattr(u, 'is_doctor', False))
def prescriptions(request):
    doctor_profile, _ = DoctorProfile.objects.get_or_create(user=request.user, defaults={"specialization": "General"})
    if request.method == "POST":
        patient_id = request.POST.get("patient_id")
        patient_name = request.POST.get("patient_name", "")
        medication = request.POST.get("medication", "")
        instructions = request.POST.get("instructions", "")
        amount_str = request.POST.get("amount", "0")
        try:
            amount = float(amount_str)
        except ValueError:
            amount = 0
        
        if patient_id and medication:
            try:
                patient_profile = PatientProfile.objects.select_related("user").get(id=patient_id)
                patient_name = patient_profile.user.get_full_name() or patient_profile.user.username
            except PatientProfile.DoesNotExist:
                patient_name = patient_name or "Unknown"
                
            Prescription.objects.create(
                doctor=doctor_profile,
                patient_name=patient_name,
                medication=medication,
                instructions=instructions,
                amount=amount,
            )
        return redirect("doctor:prescriptions")
        
    items = Prescription.objects.filter(doctor=doctor_profile)
    patients = (
        PatientProfile.objects.select_related("user")
        .filter(
            appointments__doctor=doctor_profile,
            appointments__cancelled=False,
        )
        .distinct()
    )
    return render(request, "doctor/prescriptions.html", {"items": items, "patients": patients})


@login_required
@user_passes_test(lambda u: getattr(u, 'is_doctor', False))
def patients(request):
    doctor_profile, _ = DoctorProfile.objects.get_or_create(user=request.user, defaults={"specialization": "General"})
    items = (
        PatientProfile.objects.select_related("user")
        .filter(
            appointments__doctor=doctor_profile,
        )
        .distinct()
    )
    return render(request, "doctor/patients.html", {"patients": items})


@login_required
@user_passes_test(lambda u: getattr(u, 'is_doctor', False))
def patient_detail(request, patient_id):
    doctor_profile, _ = DoctorProfile.objects.get_or_create(user=request.user, defaults={"specialization": "General"})
    patient = PatientProfile.objects.select_related("user").get(id=patient_id)
    appointments = Appointment.objects.filter(doctor=doctor_profile, patient=patient)
    can_add = appointments.filter(accepted=True).exists()
    
    # Handle form submission for adding medical records
    if request.method == "POST" and can_add:
        MedicalRecord.objects.create(
            patient=patient,
            doctor=doctor_profile,
            diagnosis=request.POST.get("diagnosis"),
            allergies=request.POST.get("allergies", ""),
            medications=request.POST.get("medications", ""),
            notes=request.POST.get("notes", ""),
        )
        
        # Handle file attachment if provided
        if 'attachment' in request.FILES:
            record = MedicalRecord.objects.filter(patient=patient).latest('created_at')
            record.attachment = request.FILES['attachment']
            record.save()
    
    records = MedicalRecord.objects.filter(patient=patient).select_related("doctor", "doctor__user")
    prescriptions = Prescription.objects.filter(doctor=doctor_profile, patient_name=patient.user.get_full_name() or patient.user.username)
    
    return render(request, "doctor/patient_detail.html", {
        "patient": patient, 
        "appointments": appointments, 
        "records": records, 
        "prescriptions": prescriptions,
        "can_add": can_add
    })


@login_required
@user_passes_test(lambda u: getattr(u, 'is_doctor', False))
def add_record(request, patient_id):
    if request.method == "POST":
        patient = PatientProfile.objects.get(id=patient_id)
        doctor_profile = DoctorProfile.objects.get(user=request.user)
        
        # Check if doctor has accepted appointment with this patient
        if Appointment.objects.filter(doctor=doctor_profile, patient=patient, accepted=True).exists():
            MedicalRecord.objects.create(
                patient=patient,
                doctor=doctor_profile,
                diagnosis=request.POST.get("diagnosis"),
                treatment=request.POST.get("treatment", ""),
                notes=request.POST.get("notes", ""),
                allergies=request.POST.get("allergies", ""),
                medications=request.POST.get("medications", ""),
            )
            
            # Handle file attachment if provided
            if 'attachment' in request.FILES:
                record = MedicalRecord.objects.filter(patient=patient).latest('created_at')
                record.attachment = request.FILES['attachment']
                record.save()
                
        return redirect("doctor:patient_detail", patient_id=patient_id)
    return redirect("doctor:patient_detail", patient_id=patient_id)


@login_required
@user_passes_test(lambda u: getattr(u, 'is_doctor', False))
def accept_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    appointment.accepted = True
    appointment.save()
    return redirect("doctor:schedule")


@login_required
@user_passes_test(lambda u: getattr(u, 'is_doctor', False))
def complete_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    appointment.completed = True
    appointment.save()
    return redirect("doctor:schedule")


@login_required
@user_passes_test(lambda u: getattr(u, 'is_doctor', False))
def cancel_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    appointment.cancelled = True
    appointment.save()
    return redirect("doctor:schedule")


@login_required
@user_passes_test(lambda u: getattr(u, 'is_doctor', False))
def edit_profile(request):
    doctor_profile = get_object_or_404(DoctorProfile, user=request.user)
    
    if request.method == "POST":
        form = DoctorProfileEditForm(request.POST, request.FILES, instance=doctor_profile)
        if form.is_valid():
            form.save()
            return redirect('accounts:profile')
    else:
        form = DoctorProfileEditForm(instance=doctor_profile)
    
    context = {
        'form': form,
        'current_image': doctor_profile.profile_image if doctor_profile.profile_image else None
    }
    return render(request, 'doctor/edit_profile.html', context)


def all_doctors(request):
    doctors = DoctorProfile.objects.select_related("user").all()
    return render(request, "doctor/all_doctors.html", {"doctors": doctors})

