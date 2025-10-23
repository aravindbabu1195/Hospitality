from django.contrib import admin

from Admin.models import Facility, Department, Resource

# Register your models here.
@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = ("name","location")


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name","facility")


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ("name","department","quantity")