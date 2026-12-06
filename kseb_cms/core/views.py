from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, Avg, Q
from django.db.models.functions import TruncMonth
from django.shortcuts import render
from django.utils import timezone
from datetime import timedelta

from complaints.models import Complaint, ComplaintCategory, ServiceRequest, Feedback
from locations.models import Area


def home_view(request):
    if request.user.is_authenticated:
        from django.shortcuts import redirect
        return redirect('core:dashboard')
    stats = {
        'total_complaints': Complaint.objects.count(),
        'resolved_complaints': Complaint.objects.filter(status=Complaint.Status.RESOLVED).count(),
        'total_areas': Area.objects.count(),
        'avg_rating': Feedback.objects.aggregate(avg=Avg('rating'))['avg'] or 0,
    }
    categories = ComplaintCategory.objects.all()
    return render(request, 'core/home.html', {'stats': stats, 'categories': categories})


@login_required
def dashboard_view(request):
    user = request.user
    if user.is_admin_role:
        return admin_dashboard(request)
    elif user.is_officer:
        return officer_dashboard(request)
    elif user.is_technician:
        return technician_dashboard(request)
    else:
        return citizen_dashboard(request)


def citizen_dashboard(request):
    user = request.user
    complaints = Complaint.objects.filter(user=user)
    context = {
        'total': complaints.count(),
        'pending': complaints.filter(status__in=[
            Complaint.Status.SUBMITTED, Complaint.Status.UNDER_REVIEW, Complaint.Status.ASSIGNED,
            Complaint.Status.TECHNICIAN_ON_WAY]).count(),
        'in_progress': complaints.filter(status=Complaint.Status.IN_PROGRESS).count(),
        'resolved': complaints.filter(status=Complaint.Status.RESOLVED).count(),
        'recent_complaints': complaints[:5],
        'service_requests': ServiceRequest.objects.filter(user=user)[:5],
    }
    return render(request, 'core/dashboard_citizen.html', context)


def officer_dashboard(request):
    user = request.user
    complaints = Complaint.objects.filter(assigned_officer=user)
    context = {
        'total': complaints.count(),
        'unassigned_technician': complaints.filter(assigned_technician__isnull=True).exclude(
            status__in=[Complaint.Status.RESOLVED, Complaint.Status.CLOSED, Complaint.Status.CANCELLED]).count(),
        'in_progress': complaints.filter(status=Complaint.Status.IN_PROGRESS).count(),
        'resolved': complaints.filter(status=Complaint.Status.RESOLVED).count(),
        'emergency': complaints.filter(is_emergency=True).exclude(
            status__in=[Complaint.Status.RESOLVED, Complaint.Status.CLOSED]).count(),
        'recent_complaints': complaints[:8],
    }
    return render(request, 'core/dashboard_officer.html', context)


def technician_dashboard(request):
    user = request.user
    complaints = Complaint.objects.filter(assigned_technician=user)
    context = {
        'total': complaints.count(),
        'assigned': complaints.filter(status=Complaint.Status.ASSIGNED).count(),
        'in_progress': complaints.filter(
            status__in=[Complaint.Status.TECHNICIAN_ON_WAY, Complaint.Status.IN_PROGRESS]).count(),
        'resolved': complaints.filter(status=Complaint.Status.RESOLVED).count(),
        'recent_complaints': complaints[:8],
    }
    return render(request, 'core/dashboard_technician.html', context)


def admin_dashboard(request):
    complaints = Complaint.objects.all()
    context = {
        'total': complaints.count(),
        'pending': complaints.filter(status=Complaint.Status.SUBMITTED).count(),
        'in_progress': complaints.filter(status__in=[
            Complaint.Status.ASSIGNED, Complaint.Status.TECHNICIAN_ON_WAY, Complaint.Status.IN_PROGRESS]).count(),
        'resolved': complaints.filter(status=Complaint.Status.RESOLVED).count(),
        'emergency': complaints.filter(is_emergency=True).exclude(
            status__in=[Complaint.Status.RESOLVED, Complaint.Status.CLOSED]).count(),
        'total_users': user_count(),
        'pending_service_requests': ServiceRequest.objects.filter(status=ServiceRequest.Status.PENDING).count(),
        'recent_complaints': complaints.select_related('category', 'user')[:8],
        'category_stats': ComplaintCategory.objects.annotate(total=Count('complaints')).order_by('-total')[:6],
        'recent_feedbacks': Feedback.objects.select_related('complaint__user').order_by('-created_at')[:5],
    }
    return render(request, 'core/dashboard_admin.html', context)


def user_count():
    from accounts.models import User
    return User.objects.count()


@user_passes_test(lambda u: u.is_authenticated and u.is_admin_role, login_url='accounts:login')
def analytics_view(request):
    complaints = Complaint.objects.all()

    status_data = list(complaints.values('status').annotate(count=Count('id')).order_by('status'))
    category_data = list(ComplaintCategory.objects.annotate(count=Count('complaints')).values('name', 'count'))
    area_data = list(Area.objects.annotate(count=Count('complaints')).values('name', 'count').order_by('-count')[:10])

    six_months_ago = timezone.now() - timedelta(days=180)
    monthly = (complaints.filter(created_at__gte=six_months_ago)
               .annotate(month=TruncMonth('created_at'))
               .values('month').annotate(count=Count('id')).order_by('month'))
    monthly_data = [{'month': m['month'].strftime('%b %Y'), 'count': m['count']} for m in monthly]

    avg_resolution = [c.resolution_time_hours for c in complaints.filter(
        status=Complaint.Status.RESOLVED) if c.resolution_time_hours is not None]
    avg_resolution_time = round(sum(avg_resolution) / len(avg_resolution), 1) if avg_resolution else 0

    avg_rating = Feedback.objects.aggregate(avg=Avg('rating'))['avg'] or 0

    context = {
        'status_data': status_data,
        'category_data': category_data,
        'area_data': area_data,
        'monthly_data': monthly_data,
        'avg_resolution_time': avg_resolution_time,
        'avg_rating': round(avg_rating, 2),
        'total_complaints': complaints.count(),
        'total_feedback': Feedback.objects.count(),
    }
    return render(request, 'core/analytics.html', context)


def about_view(request):
    return render(request, 'core/about.html')
