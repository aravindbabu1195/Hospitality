from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.contrib.auth.views import LoginView, LogoutView
from .forms import PatientRegistrationForm, DoctorRegistrationForm, DoctorProfileExtraForm, LoginForm
from doctor.models import DoctorProfile
from django.urls import reverse


def home(request):
    return render(request, "index.html")


def register_patient(request):
    if request.method == "POST":
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("patient:dashboard")
    else:
        form = PatientRegistrationForm()
    return render(request, "admin/register.html", {"form": form, "role": "Patient"})


def register_doctor(request):
    if request.method == "POST":
        form = DoctorRegistrationForm(request.POST)
        extra = DoctorProfileExtraForm(request.POST, request.FILES)
        if form.is_valid() and extra.is_valid():
            user = form.save()
            doctor_profile = DoctorProfile.objects.create(
                user=user,
                specialization=extra.cleaned_data.get("specialization"),
                bio=extra.cleaned_data.get("bio", ""),
                room=extra.cleaned_data.get("room"),
                facility=extra.cleaned_data.get("facility"),
                department=extra.cleaned_data.get("department"),
                resource=extra.cleaned_data.get("resource"),
                profile_image=extra.cleaned_data.get("profile_image"),
            )
            login(request, user)
            return redirect("doctor:dashboard")
    else:
        form = DoctorRegistrationForm()
        extra = DoctorProfileExtraForm()
    return render(request, "admin/register_doctor.html", {"form": form, "extra": extra, "role": "Doctor"})


class SignInView(LoginView):
    template_name = "admin/login.html"
    form_class = LoginForm

    def get_success_url(self):
        user = self.request.user
        if getattr(user, "is_staff", False) or getattr(user, "is_admin", False):
            return reverse("adminapp:dashboard")
        if getattr(user, "is_doctor", False):
            return reverse("doctor:dashboard")
        if getattr(user, "is_patient", False):
            return reverse("patient:dashboard")
        return "/"


class SignOutView(LogoutView):
    next_page = "/"


@login_required
def profile(request):
    return render(request, "profile.html")


@login_required
def dashboard_redirect(request):
    user = request.user
    if getattr(user, "is_staff", False) or getattr(user, "is_admin", False):
        return redirect("adminapp:dashboard")
    if getattr(user, "is_doctor", False):
        return redirect("doctor:dashboard")
    if getattr(user, "is_patient", False):
        return redirect("patient:dashboard")
    return redirect("accounts:home")


