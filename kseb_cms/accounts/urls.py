from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.KsebLoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('profile/', views.profile_view, name='profile'),
    path('users/', views.manage_users_view, name='manage_users'),
    path('users/create/', views.create_staff_view, name='create_staff'),
    path('users/<int:pk>/toggle/', views.toggle_user_active, name='toggle_user_active'),
]
