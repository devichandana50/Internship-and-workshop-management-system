# admin_app/urls.py
from django.urls import path
from . import views

app_name = 'admin_app'

urlpatterns = [
    path('manage-organizations/', views.manage_organizations, name='manage_organizations'),
    path('block-organization/<int:org_id>/', views.block_organization, name='block_organization'),
    path('unblock-organization/<int:org_id>/', views.unblock_organization, name='unblock_organization'),
    path('manage-internship-posts/', views.manage_internship_posts, name='manage_internship_posts'),
    path('update_internship_status/<int:internship_id>/<str:new_status>/', views.update_internship_status, name='update_internship_status'),
    path('internship/<int:internship_id>/view/', views.view_internship, name='view_internship'),
    path('manage-student/', views.manage_student, name='manage_student'),
    path('toggle-block/<int:student_id>/', views.toggle_block_student, name='toggle_block_student'),
    path('manage-workshop-posts/', views.manage_workshop_posts, name='manage_workshop_posts'),
    path('view-workshop/<int:workshop_id>/', views.view_workshop, name='view_workshop'),
    path('update-workshop-status/<int:workshop_id>/<str:new_status>/', views.update_workshop_status, name='update_workshop_status'),

     path('manage-tips/', views.manage_tips, name="manage_tips"),
    
    # Questionnaire URLs
    path('approve_questionnaire/<int:q_id>/', views.approve_questionnaire, name="approve_questionnaire"),
    path('reject_questionnaire/<int:q_id>/', views.reject_questionnaire, name="reject_questionnaire"),
    path('delete_questionnaire/<int:q_id>/', views.delete_questionnaire, name="delete_questionnaire"),

    # Resource URLs
    path('approve_resource/<int:r_id>/', views.approve_resource, name="approve_resource"),
    path('reject_resource/<int:r_id>/', views.reject_resource, name="reject_resource"),
    path('delete_resource/<int:r_id>/', views.delete_resource, name="delete_resource"),

    # User Experience URLs
    path('approve_experience/<int:e_id>/', views.approve_experience, name="approve_experience"),
    path('reject_experience/<int:e_id>/', views.reject_experience, name="reject_experience"),
    path('delete_experience/<int:e_id>/', views.delete_experience, name="delete_experience"),

    path('admin_reports/', views.generate_report, name='admin_reports'),
    path('revenue-report/', views.revenue_report, name='revenue_report'),
    path('registered-organizations/', views.registered_organizations, name='registered_organizations'),

]
