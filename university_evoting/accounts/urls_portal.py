from django.urls import path
from . import views_portal

urlpatterns = [
    path('students/login/', views_portal.portal_login_student, name='portal-login-student'),
    path('students/register/', views_portal.portal_register_student, name='portal-register-student'),
    path('staff/login/', views_portal.portal_login_staff, name='portal-login-staff'),
    path('staff/register/', views_portal.portal_register_staff, name='portal-register-staff'),
    path('admin/login/', views_portal.portal_login_admin, name='portal-login-admin'),
]
