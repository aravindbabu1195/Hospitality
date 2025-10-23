from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from .models import Facility, Department, Resource
from patient.models import Appointment
from doctor.models import DoctorProfile


@staff_member_required
def dashboard(request):
    return render(request, "admin/dashboard.html", {
        "facilities": Facility.objects.count(),
        "departments": Department.objects.count(),
        "resources": Resource.objects.count(),
    })


@staff_member_required
def facility_manage(request):
    if request.method == "POST":
        if request.POST.get("delete_id"):
            Facility.objects.filter(id=request.POST.get("delete_id")).delete()
        elif request.POST.get("update_id"):
            f = Facility.objects.get(id=request.POST.get("update_id"))
            f.name = request.POST.get("name", f.name)
            f.location = request.POST.get("location", f.location)
            f.save()
        else:
            name = request.POST.get("name")
            location = request.POST.get("location", "")
            if name:
                Facility.objects.create(name=name, location=location)
    items = Facility.objects.all()
    return render(request, "admin/facilities.html", {"items": items})


@staff_member_required
def department_manage(request):
    if request.method == "POST":
        if request.POST.get("delete_id"):
            Department.objects.filter(id=request.POST.get("delete_id")).delete()
        elif request.POST.get("update_id"):
            d = Department.objects.get(id=request.POST.get("update_id"))
            d.name = request.POST.get("name", d.name)
            fac = request.POST.get("facility")
            if fac:
                d.facility_id = fac
            d.save()
        else:
            facility_id = request.POST.get("facility")
            name = request.POST.get("name")
            if facility_id and name:
                Department.objects.create(facility_id=facility_id, name=name)
    items = Department.objects.select_related("facility").all()
    facilities = Facility.objects.all()
    return render(request, "admin/departments.html", {"items": items, "facilities": facilities})


@staff_member_required
def resource_manage(request):
    if request.method == "POST":
        if request.POST.get("delete_id"):
            Resource.objects.filter(id=request.POST.get("delete_id")).delete()
        elif request.POST.get("update_id"):
            r = Resource.objects.get(id=request.POST.get("update_id"))
            r.name = request.POST.get("name", r.name)
            dep = request.POST.get("department")
            if dep:
                r.department_id = dep
            try:
                r.quantity = int(request.POST.get("quantity", r.quantity))
            except (TypeError, ValueError):
                pass
            r.save()
        else:
            dept_id = request.POST.get("department")
            name = request.POST.get("name")
            qty = request.POST.get("quantity", 0)
            if dept_id and name:
                Resource.objects.create(department_id=dept_id, name=name, quantity=int(qty))
    items = Resource.objects.select_related("department", "department__facility").all()
    departments = Department.objects.select_related("facility").all()
    return render(request, "admin/resources.html", {"items": items, "departments": departments})


@staff_member_required
def admin_appointments(request):
    doctors = DoctorProfile.objects.select_related("user").all()
    items = Appointment.objects.select_related("doctor", "patient", "patient__user", "doctor__user").all()
    return render(request, "admin/appointments.html", {"appointments": items, "doctors": doctors})

