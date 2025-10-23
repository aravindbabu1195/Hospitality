from django.urls import path
from .views import home, register_patient, register_doctor, SignInView, SignOutView, profile, dashboard_redirect

app_name = "accounts"

urlpatterns = [
    path("", home, name="home"),
    path("login/", SignInView.as_view(), name="login"),
    path("logout/", SignOutView.as_view(), name="logout"),
    path("register/patient/", register_patient, name="register_patient"),
    path("register/doctor/", register_doctor, name="register_doctor"),
    path("profile/", profile, name="profile"),
    path("dashboard/", dashboard_redirect, name="dashboard_redirect"),
]


