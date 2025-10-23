from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import redirect, render, get_object_or_404
from django.utils import timezone
from .models import PatientProfile, MedicalRecord, Appointment, Payment
from doctor.models import DoctorProfile, Prescription
import uuid


@login_required
@user_passes_test(lambda u: getattr(u, 'is_patient', False))
def dashboard(request):
    return render(request, "patient/dashboard.html")


@login_required
@user_passes_test(lambda u: getattr(u, 'is_patient', False))
def book_appointment(request):
    doctors = DoctorProfile.objects.all()
    if not doctors.exists():
        # If no doctors exist, show a message
        return render(request, "patient/book.html", {"doctors": doctors, "no_doctors": True})
    
    if request.method == "POST":
        doctor_id = request.POST.get("doctor")
        when = request.POST.get("when")
        reason = request.POST.get("reason", "")
        patient_profile, _ = PatientProfile.objects.get_or_create(user=request.user)
        scheduled_for = timezone.datetime.fromisoformat(when)
        doctor = DoctorProfile.objects.get(id=doctor_id)
        conflict = Appointment.objects.filter(doctor=doctor, scheduled_for=scheduled_for, cancelled=False).exists()
        if conflict:
            return render(request, "patient/book.html", {"doctors": doctors, "error": "Selected time is not available. Please choose another."})
        Appointment.objects.create(patient=patient_profile, doctor=doctor, scheduled_for=scheduled_for, reason=reason)
        return redirect("patient:appointments")
    return render(request, "patient/book.html", {"doctors": doctors})


@login_required
@user_passes_test(lambda u: getattr(u, 'is_patient', False))
def list_appointments(request):
    patient_profile, _ = PatientProfile.objects.get_or_create(user=request.user)
    items = patient_profile.appointments.select_related("doctor", "doctor__user").all()
    return render(request, "patient/appointments.html", {"appointments": items})


@login_required
@user_passes_test(lambda u: getattr(u, 'is_patient', False))
def medical_records(request):
    patient_profile, _ = PatientProfile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        MedicalRecord.objects.create(
            patient=patient_profile,
            diagnosis=request.POST.get("diagnosis"),
            allergies=request.POST.get("allergies", ""),
            medications=request.POST.get("medications", ""),
            notes=request.POST.get("notes", ""),
        )
    records = patient_profile.records.select_related("doctor", "doctor__user").all()
    return render(request, "patient/medical_records.html", {"records": records})


@login_required
@user_passes_test(lambda u: getattr(u, 'is_patient', False))
def resources(request):
    return render(request, "patient/health_resources.html")


@login_required
@user_passes_test(lambda u: getattr(u, 'is_patient', False))
def billing(request):
    patient_profile, _ = PatientProfile.objects.get_or_create(user=request.user)
    patient_name = request.user.get_full_name() or request.user.username

    latest_payment = patient_profile.payments.filter(status="paid").order_by('-paid_at', '-created_at').first()
    payment_time = latest_payment.paid_at or latest_payment.created_at if latest_payment else None

    prescriptions = Prescription.objects.filter(patient_name=patient_name, voided=False)
    if payment_time:
        prescriptions = prescriptions.filter(created_at__gt=payment_time)

    total = sum([p.amount for p in prescriptions]) if prescriptions else 0

    paid = bool(latest_payment) and total == 0

    if request.method == "POST" and total > 0 and not paid:
        reference = str(uuid.uuid4())[:8]
        pay = Payment.objects.create(
            patient=patient_profile,
            total_amount=total,
            status="paid",
            reference=reference,
            paid_at=timezone.now(),
        )
        latest_payment = pay
        paid = True
        # After payment, prescriptions set becomes empty for this session
        prescriptions = Prescription.objects.filter(patient_name=patient_name, voided=False, created_at__gt=pay.paid_at)
        total = 0

    return render(request, "patient/billing.html", {
        "prescriptions": prescriptions,
        "total": total,
        "payment": latest_payment,
        "paid": paid,
    })


@login_required
@user_passes_test(lambda u: getattr(u, 'is_patient', False))
def cancel_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    appointment.cancelled = True
    appointment.save()
    return redirect("patient:appointments")


@login_required
@user_passes_test(lambda u: getattr(u, 'is_patient', False))
def reschedule_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    if request.method == "POST":
        when = request.POST.get("when")
        appointment.scheduled_for = timezone.datetime.fromisoformat(when)
        appointment.save()
        return redirect("patient:appointments")
    return render(request, "patient/reschedule.html", {"appointment": appointment})


@login_required
@user_passes_test(lambda u: getattr(u, 'is_patient', False))
def edit_profile(request):
    patient_profile = get_object_or_404(PatientProfile, user=request.user)
    
    if request.method == "POST":
        form = PatientProfileEditForm(request.POST, instance=patient_profile)
        if form.is_valid():
            form.save()
            return redirect('accounts:profile')
    else:
        form = PatientProfileEditForm(instance=patient_profile)
    
    return render(request, 'patient/edit_profile.html', {'form': form})


@login_required
@user_passes_test(lambda u: getattr(u, 'is_patient', False))
def cancel_prescription(request, rx_id):
    patient_profile, _ = PatientProfile.objects.get_or_create(user=request.user)
    patient_name = request.user.get_full_name() or request.user.username

    latest_payment = patient_profile.payments.filter(status="paid").order_by('-paid_at', '-created_at').first()
    payment_time = latest_payment.paid_at or latest_payment.created_at if latest_payment else None

    rx = get_object_or_404(Prescription, id=rx_id)
    if rx.patient_name != patient_name:
        return redirect("patient:billing")
    # Disallow cancelling prescriptions included in already-paid batch
    if payment_time and rx.created_at <= payment_time:
        return redirect("patient:billing")

    if request.method == "POST":
        rx.voided = True
        rx.save()
    return redirect("patient:billing")

