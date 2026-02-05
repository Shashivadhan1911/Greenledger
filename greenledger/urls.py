"""
URL configuration for greenledger project.
Enhanced with dual-login vendor management system
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render

# Import views
from accounts import views as account_views
from vendors import registration_views
import owner_views


# Landing pages
def home_view(request):
    """Home/Landing page"""
    return render(request, 'landing/home.html')

def about_view(request):
    """About page"""
    return render(request, 'landing/about.html')

def services_view(request):
    """Services page"""
    return render(request, 'landing/services.html')

def contact_view(request):
    """Contact page"""
    return render(request, 'landing/contact.html')


urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # Landing Pages
    path('', home_view, name='home'),
    path('about/', about_view, name='about'),
    path('services/', services_view, name='services'),
    path('contact/', contact_view, name='contact'),
    
    # Dual-Login System
    path('login/vendor/', account_views.vendor_login, name='vendor_login'),
    path('login/owner/', account_views.owner_login, name='owner_login'),
    path('vendor/pending/', account_views.vendor_pending, name='vendor_pending'),
    
    # Registration
    path('vendor/register/', registration_views.vendor_register, name='vendor_register'),
    path('owner/register/', account_views.owner_register, name='owner_register'),
    
    # Owner Dashboard & Management
    path('owner/dashboard/', owner_views.owner_dashboard, name='owner_dashboard'),
    path('owner/approvals/', owner_views.vendor_approvals, name='vendor_approvals'),
    path('owner/approve/<int:vendor_id>/', owner_views.approve_vendor_action, name='approve_vendor'),
    path('owner/reject/<int:vendor_id>/', owner_views.reject_vendor_action, name='reject_vendor'),
    path('owner/vendors/', owner_views.all_vendors, name='all_vendors'),
    path('owner/vendors/<int:vendor_id>/', owner_views.vendor_details, name='vendor_details'),
    path('owner/vendors/<int:vendor_id>/statistics/', owner_views.vendor_statistics, name='vendor_statistics'),
    path('owner/activities/', owner_views.all_activities, name='all_activities'),
    path('owner/data-management/', owner_views.data_management, name='data_management'),
    path('owner/clear-vendor/<int:vendor_id>/', owner_views.clear_vendor_data_action, name='clear_vendor_data'),
    path('owner/clear-all-vendors/', owner_views.clear_all_vendor_data_action, name='clear_all_vendor_data'),
    
    # Existing Apps
    path('accounts/', include('accounts.urls')),
    path('vendors/', include('vendors.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
