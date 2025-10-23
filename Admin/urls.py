from django.urls import path
from .views import dashboard, facility_manage, department_manage, resource_manage, admin_appointments

app_name = "adminapp"

urlpatterns = [
    path("", dashboard, name="dashboard"),
    path("facilities/", facility_manage, name="facilities"),
    path("departments/", department_manage, name="departments"),
    path("resources/", resource_manage, name="resources"),
    path("appointments/", admin_appointments, name="appointments"),
]

