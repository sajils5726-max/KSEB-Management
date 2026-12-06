from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib.auth.decorators import user_passes_test

from .forms import CitizenRegistrationForm, KsebLoginForm, ProfileUpdateForm, StaffCreationForm
from .models import User


class KsebLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = KsebLoginForm
    redirect_authenticated_user = True


def register_view(request):
    if request.user.is_authenticated:
        return redirect('core:dashboard')
    if request.method == 'POST':
        form = CitizenRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful! Welcome to KSEB Complaint Management System.")
            return redirect('core:dashboard')
    else:
        form = CitizenRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('core:home')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})


def is_admin(user):
    return user.is_authenticated and user.is_admin_role


@user_passes_test(is_admin, login_url='accounts:login')
def manage_users_view(request):
    role_filter = request.GET.get('role', '')
    users = User.objects.exclude(id=request.user.id).order_by('-created_at')
    if role_filter:
        users = users.filter(role=role_filter)
    return render(request, 'accounts/manage_users.html', {
        'users': users,
        'role_filter': role_filter,
        'roles': User.Role.choices,
    })


@user_passes_test(is_admin, login_url='accounts:login')
def create_staff_view(request):
    if request.method == 'POST':
        form = StaffCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"{user.get_role_display()} account created for {user.get_full_name()}.")
            return redirect('accounts:manage_users')
    else:
        form = StaffCreationForm()
    return render(request, 'accounts/create_staff.html', {'form': form})


@user_passes_test(is_admin, login_url='accounts:login')
def toggle_user_active(request, pk):
    user = get_object_or_404(User, pk=pk)
    user.is_active = not user.is_active
    user.save()
    messages.success(request, f"{user.username} has been {'activated' if user.is_active else 'deactivated'}.")
    return redirect('accounts:manage_users')
