import random
import string
from django.conf import settings
from django.db import models
from django.utils import timezone

User = settings.AUTH_USER_MODEL


class ComplaintCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=255, blank=True)
    icon = models.CharField(max_length=50, default='bi-lightning-charge',
                             help_text="Bootstrap icon class")
    default_priority = models.CharField(
        max_length=10,
        choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical')],
        default='medium'
    )

    class Meta:
        verbose_name_plural = 'Complaint Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class SubCategory(models.Model):
    category = models.ForeignKey(ComplaintCategory, on_delete=models.CASCADE, related_name='subcategories')
    name = models.CharField(max_length=150)

    class Meta:
        verbose_name_plural = 'Sub Categories'
        ordering = ['category__name', 'name']
        unique_together = ('category', 'name')

    def __str__(self):
        return f"{self.name} ({self.category.name})"


def generate_complaint_id():
    year = timezone.now().year
    suffix = ''.join(random.choices(string.digits, k=6))
    return f"KSEB-{year}-{suffix}"


class Complaint(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = 'submitted', 'Submitted'
        UNDER_REVIEW = 'under_review', 'Under Review'
        ASSIGNED = 'assigned', 'Assigned'
        TECHNICIAN_ON_WAY = 'technician_on_way', 'Technician On the Way'
        IN_PROGRESS = 'in_progress', 'In Progress'
        RESOLVED = 'resolved', 'Resolved'
        CLOSED = 'closed', 'Closed'
        CANCELLED = 'cancelled', 'Cancelled'

    class Priority(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'
        CRITICAL = 'critical', 'Critical'

    complaint_id = models.CharField(max_length=20, unique=True, default=generate_complaint_id, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='complaints')
    category = models.ForeignKey(ComplaintCategory, on_delete=models.PROTECT, related_name='complaints')
    sub_category = models.ForeignKey(
        SubCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='complaints'
    )
    area = models.ForeignKey('locations.Area', on_delete=models.PROTECT, related_name='complaints')
    description = models.TextField()
    attachment = models.FileField(upload_to='complaint_attachments/', blank=True, null=True)

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SUBMITTED)
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    is_emergency = models.BooleanField(default=False)

    assigned_officer = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='officer_complaints', limit_choices_to={'role': 'officer'}
    )
    assigned_technician = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='technician_complaints', limit_choices_to={'role': 'technician'}
    )

    resolution_remarks = models.TextField(blank=True)
    completion_proof = models.FileField(upload_to='completion_proofs/', blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.complaint_id} - {self.category.name}"

    def save(self, *args, **kwargs):
        if self.status == self.Status.RESOLVED and not self.resolved_at:
            self.resolved_at = timezone.now()
        super().save(*args, **kwargs)

    @property
    def status_badge_class(self):
        mapping = {
            self.Status.SUBMITTED: 'secondary',
            self.Status.UNDER_REVIEW: 'info',
            self.Status.ASSIGNED: 'primary',
            self.Status.TECHNICIAN_ON_WAY: 'primary',
            self.Status.IN_PROGRESS: 'warning',
            self.Status.RESOLVED: 'success',
            self.Status.CLOSED: 'dark',
            self.Status.CANCELLED: 'danger',
        }
        return mapping.get(self.status, 'secondary')

    @property
    def priority_badge_class(self):
        mapping = {
            self.Priority.LOW: 'success',
            self.Priority.MEDIUM: 'warning',
            self.Priority.HIGH: 'danger',
            self.Priority.CRITICAL: 'dark',
        }
        return mapping.get(self.priority, 'secondary')

    @property
    def resolution_time_hours(self):
        if self.resolved_at:
            delta = self.resolved_at - self.created_at
            return round(delta.total_seconds() / 3600, 1)
        return None

    def has_feedback(self):
        return hasattr(self, 'feedback')


class ComplaintStatusHistory(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name='history')
    status = models.CharField(max_length=20, choices=Complaint.Status.choices)
    remarks = models.CharField(max_length=500, blank=True)
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']
        verbose_name_plural = 'Complaint status histories'

    def __str__(self):
        return f"{self.complaint.complaint_id} -> {self.status}"


class Feedback(models.Model):
    complaint = models.OneToOneField(Complaint, on_delete=models.CASCADE, related_name='feedback')
    rating = models.PositiveSmallIntegerField(choices=[(i, str(i)) for i in range(1, 6)])
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback for {self.complaint.complaint_id} - {self.rating}★"


class ServiceRequest(models.Model):
    class RequestType(models.TextChoices):
        NEW_CONNECTION = 'new_connection', 'New Electricity Connection'
        METER_SERVICE = 'meter_service', 'Meter-related Service'
        NAME_CHANGE = 'name_change', 'Name Change'
        ADDRESS_CHANGE = 'address_change', 'Address Change'
        CONNECTION_MODIFICATION = 'connection_modification', 'Service Connection Modification'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        IN_PROGRESS = 'in_progress', 'In Progress'
        COMPLETED = 'completed', 'Completed'
        REJECTED = 'rejected', 'Rejected'

    request_id = models.CharField(max_length=20, unique=True, editable=False, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='service_requests')
    area = models.ForeignKey('locations.Area', on_delete=models.PROTECT, related_name='service_requests')
    request_type = models.CharField(max_length=30, choices=RequestType.choices)
    description = models.TextField()
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.PENDING)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.request_id:
            self.request_id = 'SR-' + ''.join(random.choices(string.digits, k=8))
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.request_id} - {self.get_request_type_display()}"
