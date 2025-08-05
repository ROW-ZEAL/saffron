from django.urls import path
from account.views import (
    SendPasswordResetEmailView, UserChangePasswordView, UserLoginView, 
    UserProfileView, UserRegistrationView, UserPasswordResetView,
    AdminRegistrationView, AdminRequestListView, AdminRequestActionView,
    AdminLoginView
)
urlpatterns = [
    path('register/', UserRegistrationView.as_view(), name='register'),
    path('login/', UserLoginView.as_view(), name='login'),
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('changepassword/', UserChangePasswordView.as_view(), name='changepassword'),
    path('send-reset-password-email/', SendPasswordResetEmailView.as_view(), name='send-reset-password-email'),
    path('reset-password/<uid>/<token>/', UserPasswordResetView.as_view(), name='reset-password'),
    
    # Admin registration and management URLs
    path('admin-register/', AdminRegistrationView.as_view(), name='admin-register'),
    path('admin-login/', AdminLoginView.as_view(), name='admin-login'),
    path('admin-requests/', AdminRequestListView.as_view(), name='admin-requests'),
    path('admin-request/<int:request_id>/<str:action>/', AdminRequestActionView.as_view(), name='admin-request-action'),
]