from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.db.models import Q, Avg, Count
from django.shortcuts import render, redirect, get_object_or_404

from .forms import (ComplaintForm, ComplaintTrackForm, AssignOfficerForm, AssignTechnicianForm,
                     TechnicianUpdateForm, OfficerStatusUpdateForm, FeedbackForm, ServiceRequestForm,
                     CategoryForm)
from .models import Complaint, ComplaintStatusHistory, ComplaintCategory, ServiceRequest, SubCategory
from notifications.utils import notify


def is_admin(user):
    return user.is_authenticated and user.is_admin_role


def is_officer(user):
    return user.is_authenticated and user.is_officer


def is_technician(user):
    return user.is_authenticated and user.is_technician


def is_citizen(user):
    return user.is_authenticated and user.is_citizen


# ---------- CITIZEN ----------

def _category_subcategory_map():
    """Build {category_id: [{id, name}, ...]} for client-side dropdown filtering."""
    data = {}
    for sub in SubCategory.objects.select_related('category').all():
        data.setdefault(str(sub.category_id), []).append({'id': sub.id, 'name': sub.name})
    return data


@login_required
def submit_complaint(request):
    if request.method == 'POST':
        form = ComplaintForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.user = request.user
            if complaint.is_emergency:
                complaint.priority = Complaint.Priority.CRITICAL
            else:
                complaint.priority = complaint.category.default_priority
            complaint.save()
            ComplaintStatusHistory.objects.create(
                complaint=complaint, status=complaint.status, changed_by=request.user,
                remarks="Complaint registered by citizen."
            )
            notify(request.user, f"Your complaint {complaint.complaint_id} has been registered successfully.",
                   link=f"/complaints/{complaint.complaint_id}/")
            messages.success(request, f"Complaint registered! Your Complaint ID is {complaint.complaint_id}.")
            return redirect('complaints:detail', complaint_id=complaint.complaint_id)
    else:
        form = ComplaintForm(user=request.user)
    return render(request, 'complaints/submit_complaint.html', {
        'form': form,
        'subcategory_map': _category_subcategory_map(),
    })


@login_required
def my_complaints(request):
    complaints = Complaint.objects.filter(user=request.user)
    status_filter = request.GET.get('status', '')
    if status_filter:
        complaints = complaints.filter(status=status_filter)
    paginator = Paginator(complaints, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'complaints/my_complaints.html', {
        'page_obj': page_obj, 'status_choices': Complaint.Status.choices, 'status_filter': status_filter,
    })


def track_complaint(request):
    complaint = None
    if request.method == 'POST':
        form = ComplaintTrackForm(request.POST)
        if form.is_valid():
            complaint = Complaint.objects.filter(
                complaint_id__iexact=form.cleaned_data['complaint_id'].strip()
            ).first()
            if not complaint:
                messages.error(request, "No complaint found with that ID. Please check and try again.")
    else:
        form = ComplaintTrackForm()
    return render(request, 'complaints/track_complaint.html', {'form': form, 'complaint': complaint})


@login_required
def complaint_detail(request, complaint_id):
    complaint = get_object_or_404(Complaint, complaint_id=complaint_id)
    user = request.user
    allowed = (
        user.is_admin_role or complaint.user_id == user.id or
        complaint.assigned_officer_id == user.id or complaint.assigned_technician_id == user.id or
        (user.is_officer and complaint.area_id == user.area_id) or
        (user.is_technician and complaint.area_id == user.area_id)
    )
    if not allowed:
        messages.error(request, "You do not have permission to view this complaint.")
        return redirect('core:dashboard')

    feedback_form = None
    if user.is_citizen and complaint.status == Complaint.Status.RESOLVED and not complaint.has_feedback():
        feedback_form = FeedbackForm()

    return render(request, 'complaints/complaint_detail.html', {
        'complaint': complaint,
        'history': complaint.history.all(),
        'feedback_form': feedback_form,
    })


@login_required
def cancel_complaint(request, complaint_id):
    complaint = get_object_or_404(Complaint, complaint_id=complaint_id, user=request.user)
    if complaint.status in [Complaint.Status.SUBMITTED, Complaint.Status.UNDER_REVIEW]:
        complaint.status = Complaint.Status.CANCELLED
        complaint.save()
        ComplaintStatusHistory.objects.create(
            complaint=complaint, status=complaint.status, changed_by=request.user,
            remarks="Cancelled by citizen."
        )
        messages.success(request, "Complaint cancelled successfully.")
    else:
        messages.error(request, "This complaint can no longer be cancelled.")
    return redirect('complaints:detail', complaint_id=complaint.complaint_id)


@login_required
def submit_feedback(request, complaint_id):
    complaint = get_object_or_404(Complaint, complaint_id=complaint_id, user=request.user)
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.complaint = complaint
            feedback.save()
            messages.success(request, "Thank you for your feedback!")
    return redirect('complaints:detail', complaint_id=complaint.complaint_id)


# ---------- SERVICE REQUESTS ----------

@login_required
def submit_service_request(request):
    if request.method == 'POST':
        form = ServiceRequestForm(request.POST)
        if form.is_valid():
            sr = form.save(commit=False)
            sr.user = request.user
            sr.save()
            messages.success(request, f"Service request submitted. Reference ID: {sr.request_id}")
            return redirect('complaints:my_service_requests')
    else:
        form = ServiceRequestForm(initial={'area': request.user.area_id})
    return render(request, 'complaints/submit_service_request.html', {'form': form})


@login_required
def my_service_requests(request):
    requests_qs = ServiceRequest.objects.filter(user=request.user)
    return render(request, 'complaints/my_service_requests.html', {'requests': requests_qs})


# ---------- ADMIN ----------

@user_passes_test(is_admin, login_url='accounts:login')
def admin_all_complaints(request):
    complaints = Complaint.objects.select_related('category', 'area', 'user', 'assigned_officer')
    status_filter = request.GET.get('status', '')
    category_filter = request.GET.get('category', '')
    emergency_only = request.GET.get('emergency', '')
    search = request.GET.get('q', '')

    if status_filter:
        complaints = complaints.filter(status=status_filter)
    if category_filter:
        complaints = complaints.filter(category_id=category_filter)
    if emergency_only:
        complaints = complaints.filter(is_emergency=True)
    if search:
        complaints = complaints.filter(
            Q(complaint_id__icontains=search) | Q(user__username__icontains=search) |
            Q(user__first_name__icontains=search) | Q(description__icontains=search)
        )

    paginator = Paginator(complaints, 15)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'complaints/admin_all_complaints.html', {
        'page_obj': page_obj, 'status_choices': Complaint.Status.choices,
        'categories': ComplaintCategory.objects.all(),
        'status_filter': status_filter, 'category_filter': category_filter,
        'emergency_only': emergency_only, 'search': search,
    })


@user_passes_test(is_admin, login_url='accounts:login')
def admin_assign_officer(request, complaint_id):
    complaint = get_object_or_404(Complaint, complaint_id=complaint_id)
    if request.method == 'POST':
        form = AssignOfficerForm(request.POST, instance=complaint)
        if form.is_valid():
            old_officer = complaint.assigned_officer_id
            complaint = form.save(commit=False)
            if complaint.assigned_officer_id and complaint.status == Complaint.Status.SUBMITTED:
                complaint.status = Complaint.Status.ASSIGNED
            complaint.save()
            ComplaintStatusHistory.objects.create(
                complaint=complaint, status=complaint.status, changed_by=request.user,
                remarks=f"Assigned to officer {complaint.assigned_officer}." if complaint.assigned_officer else "Updated by admin."
            )
            if complaint.assigned_officer and complaint.assigned_officer_id != old_officer:
                notify(complaint.assigned_officer, f"Complaint {complaint.complaint_id} has been assigned to you.",
                       link=f"/complaints/{complaint.complaint_id}/")
            notify(complaint.user, f"Your complaint {complaint.complaint_id} status updated to {complaint.get_status_display()}.",
                   link=f"/complaints/{complaint.complaint_id}/")
            messages.success(request, "Complaint updated successfully.")
            return redirect('complaints:admin_all')
    else:
        form = AssignOfficerForm(instance=complaint)
    return render(request, 'complaints/admin_assign_officer.html', {'form': form, 'complaint': complaint})


@user_passes_test(is_admin, login_url='accounts:login')
def manage_categories(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Category added.")
            return redirect('complaints:manage_categories')
    else:
        form = CategoryForm()
    categories = ComplaintCategory.objects.annotate(total=Count('complaints'))
    return render(request, 'complaints/manage_categories.html', {'form': form, 'categories': categories})


@user_passes_test(is_admin, login_url='accounts:login')
def admin_all_service_requests(request):
    requests_qs = ServiceRequest.objects.select_related('user', 'area')
    status_filter = request.GET.get('status', '')
    if status_filter:
        requests_qs = requests_qs.filter(status=status_filter)
    return render(request, 'complaints/admin_service_requests.html', {
        'requests': requests_qs, 'status_choices': ServiceRequest.Status.choices, 'status_filter': status_filter,
    })


@user_passes_test(is_admin, login_url='accounts:login')
def admin_update_service_request(request, pk):
    sr = get_object_or_404(ServiceRequest, pk=pk)
    if request.method == 'POST':
        sr.status = request.POST.get('status', sr.status)
        sr.remarks = request.POST.get('remarks', sr.remarks)
        sr.save()
        notify(sr.user, f"Your service request {sr.request_id} is now {sr.get_status_display()}.")
        messages.success(request, "Service request updated.")
    return redirect('complaints:admin_service_requests')


# ---------- OFFICER ----------

@user_passes_test(is_officer, login_url='accounts:login')
def officer_complaints(request):
    complaints = Complaint.objects.filter(assigned_officer=request.user)
    status_filter = request.GET.get('status', '')
    if status_filter:
        complaints = complaints.filter(status=status_filter)
    return render(request, 'complaints/officer_complaints.html', {
        'complaints': complaints, 'status_choices': Complaint.Status.choices, 'status_filter': status_filter,
    })


@user_passes_test(is_officer, login_url='accounts:login')
def officer_assign_technician(request, complaint_id):
    complaint = get_object_or_404(Complaint, complaint_id=complaint_id, assigned_officer=request.user)
    if request.method == 'POST':
        form = AssignTechnicianForm(request.POST, instance=complaint)
        if form.is_valid():
            remarks = form.cleaned_data.get('remarks', '')
            complaint = form.save(commit=False)
            if complaint.assigned_technician:
                complaint.status = Complaint.Status.ASSIGNED
            complaint.save()
            ComplaintStatusHistory.objects.create(
                complaint=complaint, status=complaint.status, changed_by=request.user,
                remarks=remarks or f"Assigned to technician {complaint.assigned_technician}."
            )
            if complaint.assigned_technician:
                notify(complaint.assigned_technician, f"You have been assigned complaint {complaint.complaint_id}.",
                       link=f"/complaints/{complaint.complaint_id}/")
            notify(complaint.user, f"A technician has been assigned to your complaint {complaint.complaint_id}.")
            messages.success(request, "Technician assigned successfully.")
            return redirect('complaints:officer_complaints')
    else:
        form = AssignTechnicianForm(instance=complaint)
    return render(request, 'complaints/officer_assign_technician.html', {'form': form, 'complaint': complaint})


@user_passes_test(is_officer, login_url='accounts:login')
def officer_update_status(request, complaint_id):
    complaint = get_object_or_404(Complaint, complaint_id=complaint_id, assigned_officer=request.user)
    if request.method == 'POST':
        form = OfficerStatusUpdateForm(request.POST, instance=complaint)
        if form.is_valid():
            remarks = form.cleaned_data.get('remarks', '')
            complaint = form.save()
            ComplaintStatusHistory.objects.create(
                complaint=complaint, status=complaint.status, changed_by=request.user, remarks=remarks
            )
            notify(complaint.user, f"Your complaint {complaint.complaint_id} status updated to {complaint.get_status_display()}.",
                   link=f"/complaints/{complaint.complaint_id}/")
            messages.success(request, "Status updated.")
            return redirect('complaints:officer_complaints')
    else:
        form = OfficerStatusUpdateForm(instance=complaint)
    return render(request, 'complaints/officer_update_status.html', {'form': form, 'complaint': complaint})


@user_passes_test(is_officer, login_url='accounts:login')
def officer_technicians(request):
    from accounts.models import User
    technicians = User.objects.filter(role=User.Role.TECHNICIAN, area=request.user.area)
    tech_stats = technicians.annotate(
        active_jobs=Count('technician_complaints', filter=~Q(technician_complaints__status__in=[
            Complaint.Status.RESOLVED, Complaint.Status.CLOSED, Complaint.Status.CANCELLED]))
    )
    return render(request, 'complaints/officer_technicians.html', {'technicians': tech_stats})


# ---------- TECHNICIAN ----------

@user_passes_test(is_technician, login_url='accounts:login')
def technician_complaints(request):
    complaints = Complaint.objects.filter(assigned_technician=request.user)
    status_filter = request.GET.get('status', '')
    if status_filter:
        complaints = complaints.filter(status=status_filter)
    return render(request, 'complaints/technician_complaints.html', {
        'complaints': complaints, 'status_choices': Complaint.Status.choices, 'status_filter': status_filter,
    })


@user_passes_test(is_technician, login_url='accounts:login')
def technician_update_complaint(request, complaint_id):
    complaint = get_object_or_404(Complaint, complaint_id=complaint_id, assigned_technician=request.user)
    if request.method == 'POST':
        form = TechnicianUpdateForm(request.POST, request.FILES, instance=complaint)
        if form.is_valid():
            complaint = form.save()
            ComplaintStatusHistory.objects.create(
                complaint=complaint, status=complaint.status, changed_by=request.user,
                remarks=complaint.resolution_remarks or f"Status updated to {complaint.get_status_display()}."
            )
            notify(complaint.user, f"Your complaint {complaint.complaint_id} status updated to {complaint.get_status_display()}.",
                   link=f"/complaints/{complaint.complaint_id}/")
            messages.success(request, "Complaint updated successfully.")
            return redirect('complaints:technician_complaints')
    else:
        form = TechnicianUpdateForm(instance=complaint)
    return render(request, 'complaints/technician_update.html', {'form': form, 'complaint': complaint})
