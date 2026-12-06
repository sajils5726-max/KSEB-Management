from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class KsebUserAdmin(UserAdmin):
    list_display = ('username', 'first_name', 'last_name', 'role', 'phone_number', 'area', 'is_active')
    list_filter = ('role', 'area', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'phone_number', 'consumer_number')
    fieldsets = UserAdmin.fieldsets + (
        ('KSEB Details', {'fields': ('role', 'phone_number', 'address', 'consumer_number',
                                      'area', 'profile_photo', 'is_available')}),
    )
