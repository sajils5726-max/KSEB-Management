from django.urls import path
from . import views

app_name = 'complaints'

urlpatterns = [
    path('submit/', views.submit_complaint, name='submit'),
    path('my/', views.my_complaints, name='my_complaints'),
    path('track/', views.track_complaint, name='track'),
    path('<str:complaint_id>/', views.complaint_detail, name='detail'),
    path('<str:complaint_id>/cancel/', views.cancel_complaint, name='cancel'),
    path('<str:complaint_id>/feedback/', views.submit_feedback, name='feedback'),

    path('service-requests/submit/', views.submit_service_request, name='submit_service_request'),
    path('service-requests/my/', views.my_service_requests, name='my_service_requests'),

    path('admin/all/', views.admin_all_complaints, name='admin_all'),
    path('admin/<str:complaint_id>/assign-officer/', views.admin_assign_officer, name='admin_assign_officer'),
    path('admin/categories/', views.manage_categories, name='manage_categories'),
    path('admin/service-requests/', views.admin_all_service_requests, name='admin_service_requests'),
    path('admin/service-requests/<int:pk>/update/', views.admin_update_service_request, name='admin_update_service_request'),

    path('officer/my/', views.officer_complaints, name='officer_complaints'),
    path('officer/<str:complaint_id>/assign-technician/', views.officer_assign_technician, name='officer_assign_technician'),
    path('officer/<str:complaint_id>/update-status/', views.officer_update_status, name='officer_update_status'),
    path('officer/technicians/', views.officer_technicians, name='officer_technicians'),

    path('technician/my/', views.technician_complaints, name='technician_complaints'),
    path('technician/<str:complaint_id>/update/', views.technician_update_complaint, name='technician_update'),
]
