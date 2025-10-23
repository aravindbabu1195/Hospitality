from django.db import models


class Facility(models.Model):
    name = models.CharField(max_length=128)
    location = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return self.name


class Department(models.Model):
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name="departments")
    name = models.CharField(max_length=128)

    def __str__(self):
        return f"{self.name} - {self.facility.name}"


class Resource(models.Model):
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="resources")
    name = models.CharField(max_length=128)
    quantity = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.name} ({self.quantity})"

