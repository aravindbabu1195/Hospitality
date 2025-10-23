from django.urls import path
from . import views

app_name = "doctor"

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/stats/", views.dashboard_stats, name="dashboard_stats"),
    path("schedule/", views.schedule, name="schedule"),
    path("prescriptions/", views.prescriptions, name="prescriptions"),
    path("patients/", views.patients, name="patients"),
    path("patients/<int:patient_id>/", views.patient_detail, name="patient_detail"),
    path("patients/<int:patient_id>/record/", views.add_record, name="add_record"),
    path("appointments/<int:appointment_id>/accept/", views.accept_appointment, name="accept_appointment"),
    path("appointments/<int:appointment_id>/complete/", views.complete_appointment, name="complete_appointment"),
    path("appointments/<int:appointment_id>/cancel/", views.cancel_appointment, name="cancel_appointment"),
    path("edit-profile/", views.edit_profile, name="edit_profile"),
    path("all/", views.all_doctors, name="all_doctors"),
]

