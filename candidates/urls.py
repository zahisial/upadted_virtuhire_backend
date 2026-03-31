from django.urls import path
from . import views

urlpatterns = [
    path('apply/', views.apply, name='candidate-apply'),
    path('browse/', views.browse, name='candidate-browse'),
    path('<int:pk>/', views.candidate_detail, name='candidate-detail'),
    path('my-application/', views.my_application, name='my-application'),
    # Admin
    path('admin/list/', views.admin_list_candidates, name='admin-candidates'),
    path('admin/<int:pk>/approve/', views.approve_candidate, name='approve-candidate'),
    path('admin/<int:pk>/reject/', views.reject_candidate, name='reject-candidate'),
    path('admin/<int:pk>/request-update/', views.request_update_candidate, name='request-update-candidate'),
]
