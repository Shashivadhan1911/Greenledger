"""
Vendors URLs
"""
from django.urls import path
from . import views

app_name = 'vendors'

urlpatterns = [
    path('dashboard/', views.vendor_dashboard, name='vendor_dashboard'),
    path('enterprise/', views.enterprise_dashboard, name='enterprise_dashboard'),
    path('submit/', views.submit_emission, name='submit_emission'),
    path('simulate/', views.simulate_reduction, name='simulate_reduction'),
    path('certificate/<int:log_id>/', views.generate_certificate, name='generate_certificate'),
    path('create-profile/', views.create_profile, name='create_profile'),
]
