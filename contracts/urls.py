from django.urls import path
from . import views

urlpatterns = [
    path('', views.my_contracts, name='my-contracts'),
    path('sign/', views.sign_contract, name='sign-contract'),
    path('<int:pk>/', views.contract_detail, name='contract-detail'),
]
