"""clinic_system URL Configuration - SACCO Management System"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from .admin_views import admin_dashboard
from django.shortcuts import redirect, render

def landing_page(request):
    """Landing page for SACCO system"""
    if request.user.is_authenticated:
        return redirect('members:dashboard')
    return render(request, 'landing.html')

urlpatterns = [
    # Django Jet Admin Interface
    path('jet/', include('jet.urls', 'jet')),
    path('jet/dashboard/', include('jet.dashboard.urls', 'jet-dashboard')),
    path('admin/dashboard/', admin_dashboard, name='admin_dashboard'),
    path('admin/', admin.site.urls),
    
    # Landing page
    path('', landing_page, name='landing'),
    
    # Core SACCO Applications
    path('accounts/', include('accounts.urls')),
    path('members/', include('members.urls')),
    path('loans/', include('loans.urls')),
    path('transactions/', include('transactions.urls')),
    path('reports/', include('reports.urls')),
    path('budget/', include('budget.urls')),
    path('settings/', include('sacco_settings.urls')),
    
    # Future SACCO modules (to be implemented)
    # path('shares/', include('shares.urls')),
    # path('savings/', include('savings.urls')),
    # path('dividends/', include('dividends.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
