# core/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('inbox/', views.inbox_view, name='inbox'),
    path('clients/', views.clients_view, name='clients'),
    path('clients/create/', views.client_create, name='client_create'),
    path('clients/<int:client_id>/', views.client_detail, name='client_detail'),
    path('clients/<int:client_id>/edit/', views.client_edit, name='client_edit'),
    path('clients/<int:client_id>/financials/', views.client_financials, name='client_financials'),
    path('clients/export/', views.client_export, name='client_export'),
    path('pricing/', views.pricing_view, name='pricing'),
]