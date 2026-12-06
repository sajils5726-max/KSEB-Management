from django.conf import settings
from django.db import models


class EquipmentItem(models.Model):
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=30, unique=True)
    unit = models.CharField(max_length=20, default='pcs', help_text="e.g. pcs, meters, kg")
    quantity_in_stock = models.PositiveIntegerField(default=0)
    minimum_threshold = models.PositiveIntegerField(default=5)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"

    @property
    def is_low_stock(self):
        return self.quantity_in_stock <= self.minimum_threshold


class StockTransaction(models.Model):
    class TransactionType(models.TextChoices):
        IN = 'in', 'Stock In'
        OUT = 'out', 'Stock Out'

    item = models.ForeignKey(EquipmentItem, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=5, choices=TransactionType.choices)
    quantity = models.PositiveIntegerField()
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='material_issued', limit_choices_to={'role': 'technician'}
    )
    complaint = models.ForeignKey(
        'complaints.Complaint', on_delete=models.SET_NULL, null=True, blank=True, related_name='materials_used'
    )
    remarks = models.CharField(max_length=255, blank=True)
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                     related_name='inventory_records')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            if self.transaction_type == self.TransactionType.IN:
                self.item.quantity_in_stock += self.quantity
            else:
                self.item.quantity_in_stock = max(0, self.item.quantity_in_stock - self.quantity)
            self.item.save()

    def __str__(self):
        return f"{self.item.name} - {self.get_transaction_type_display()} ({self.quantity})"
