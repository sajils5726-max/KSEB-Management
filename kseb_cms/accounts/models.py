from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        CITIZEN = 'citizen', 'Citizen / Consumer'
        ADMIN = 'admin', 'KSEB Administrator'
        OFFICER = 'officer', 'Officer'
        TECHNICIAN = 'technician', 'Technician'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CITIZEN)
    phone_number = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    consumer_number = models.CharField(max_length=30, blank=True, help_text="KSEB Consumer Number")
    area = models.ForeignKey(
        'locations.Area', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='staff', help_text="Assigned service area (for officers/technicians)"
    )
    profile_photo = models.ImageField(upload_to='profile_photos/', blank=True, null=True)
    is_available = models.BooleanField(default=True, help_text="Technician availability status")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def is_citizen(self):
        return self.role == self.Role.CITIZEN

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN

    @property
    def is_officer(self):
        return self.role == self.Role.OFFICER

    @property
    def is_technician(self):
        return self.role == self.Role.TECHNICIAN
