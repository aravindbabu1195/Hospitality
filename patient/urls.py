from django.urls import path
from .views import dashboard, book_appointment, list_appointments, medical_records, resources, billing, cancel_appointment, reschedule_appointment, edit_profile, cancel_prescription

app_name = "patient"

urlpatterns = [
    path("dashboard/", dashboard, name="dashboard"),
    path("book/", book_appointment, name="book"),
    path("appointments/", list_appointments, name="appointments"),
    path("appointments/<int:appointment_id>/cancel/", cancel_appointment, name="cancel_appointment"),
    path("appointments/<int:appointment_id>/reschedule/", reschedule_appointment, name="reschedule_appointment"),
    path("records/", medical_records, name="records"),
    path("resources/", resources, name="resources"),
    path("billing/", billing, name="billing"),
    path("billing/prescriptions/<int:rx_id>/cancel/", cancel_prescription, name="cancel_prescription"),
    path("edit-profile/", edit_profile, name="edit_profile"),
]

