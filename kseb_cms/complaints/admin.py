from django.contrib import admin
from .models import Complaint, ComplaintCategory, SubCategory, ComplaintStatusHistory, Feedback, ServiceRequest


class HistoryInline(admin.TabularInline):
    model = ComplaintStatusHistory
    extra = 0
    readonly_fields = ('timestamp',)


class SubCategoryInline(admin.TabularInline):
    model = SubCategory
    extra = 1


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('complaint_id', 'category', 'sub_category', 'user', 'area', 'status', 'priority', 'is_emergency', 'created_at')
    list_filter = ('status', 'priority', 'is_emergency', 'category', 'area')
    search_fields = ('complaint_id', 'user__username', 'description')
    inlines = [HistoryInline]
    readonly_fields = ('complaint_id', 'created_at', 'updated_at', 'resolved_at')


@admin.register(ComplaintCategory)
class ComplaintCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'default_priority', 'icon')
    inlines = [SubCategoryInline]


@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'category')
    list_filter = ('category',)
    search_fields = ('name',)


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('complaint', 'rating', 'created_at')


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = ('request_id', 'user', 'request_type', 'status', 'created_at')
    list_filter = ('status', 'request_type')
