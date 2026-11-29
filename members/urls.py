from django.urls import path
from . import views
from . import member_portal_views

app_name = 'members'

urlpatterns = [
    # SACCO Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Member Management
    path('list/', views.member_list, name='member_list'),
    path('register/', views.member_register, name='member_register'),
    path('<str:member_number>/', views.member_detail, name='member_detail'),
    path('<int:pk>/update/', views.MemberUpdateView.as_view(), name='member_update'),
    path('<str:member_number>/print/', views.member_details_print, name='member_details_print'),
    
    # Legacy patient URLs (kept for backward compatibility during transition)
    path('patient_list/', views.member_list, name='patient_list'),
    path('patient_register/', views.member_register, name='patient_register'),
    path('patient/<str:member_number>/', views.member_detail, name='patient_detail'),
    
    # AJAX Endpoints for Modals
    path('ajax/register/', views.member_register_ajax, name='member_register_ajax'),
    path('ajax/get-active-members/', views.get_active_members_ajax, name='get_active_members_ajax'),
    path('ajax/get-member-savings/<int:member_id>/', views.get_member_savings_ajax, name='get_member_savings_ajax'),
    path('ajax/<int:pk>/update/', views.member_update_modal, name='member_update_modal_ajax'),
    
    # ===== MEMBER PORTAL (Self-Service) =====
    path('portal/login/', member_portal_views.member_login, name='member_login'),
    path('portal/logout/', member_portal_views.member_logout, name='member_logout'),
    path('portal/change-password/', member_portal_views.member_change_password, name='member_change_password'),
    path('portal/dashboard/', member_portal_views.member_dashboard, name='member_dashboard'),
    path('portal/profile/', member_portal_views.member_profile, name='member_profile'),
    path('portal/savings/', member_portal_views.member_savings, name='member_savings'),
    path('portal/loans/', member_portal_views.member_loans, name='member_loans'),
    path('portal/shares/', member_portal_views.member_shares, name='member_shares'),
    path('portal/transactions/', member_portal_views.member_transactions, name='member_transactions'),
    path('portal/statement/', member_portal_views.member_statements, name='member_statement'),
    path('portal/financial-statement/', member_portal_views.member_financial_statement, name='member_financial_statement'),
]
