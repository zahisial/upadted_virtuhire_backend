from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('request-otp/', views.request_otp, name='request-otp'),
    path('verify-otp/', views.verify_otp, name='verify-otp'),
    path('me/', views.me, name='me'),
    path('profile/', views.update_profile, name='update-profile'),
    path('sign-contract/', views.sign_contract, name='sign-contract'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    # Admin endpoints
    path('admin/clients/', views.admin_list_clients, name='admin-clients'),
    path('admin/clients/<int:pk>/', views.admin_client_detail, name='admin-client-detail'),
]
