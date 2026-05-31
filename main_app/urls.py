# main_app/urls.py
from django.urls import path
from . import views

app_name = 'main_app'

urlpatterns = [
    path('', views.home, name='home'),  # Student homepage
    path('signup/choose-role/', views.choose_role, name='choose_role'),
    path('student/signup/', views.student_signup, name='student_signup'),
    path('organization/signup/', views.organization_signup, name='organization_signup'),
    path('login/', views.user_login, name='login'),
    path('organization/dashboard/', views.organization_dashboard, name='organization_dashboard'),
    path('custom-admin/admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('custom-admin/logout/', views.admin_logout, name='admin_logout'),
    path('organization/logout/', views.organization_logout, name='organization_logout'),
    path('student/logout/', views.student_logout, name='student_logout'),
]