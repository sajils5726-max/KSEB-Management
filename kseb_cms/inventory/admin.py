from django.contrib import admin
from .models import EquipmentItem, StockTransaction


@admin.register(EquipmentItem)
class EquipmentItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'quantity_in_stock', 'minimum_threshold', 'is_low_stock')
    search_fields = ('name', 'code')


@admin.register(StockTransaction)
class StockTransactionAdmin(admin.ModelAdmin):
    list_display = ('item', 'transaction_type', 'quantity', 'technician', 'created_at')
    list_filter = ('transaction_type',)
