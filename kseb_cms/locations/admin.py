from django.contrib import admin
from .models import District, Area


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ('name', 'district', 'section_code')
    list_filter = ('district',)
    search_fields = ('name', 'section_code')
