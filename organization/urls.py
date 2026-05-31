from django.urls import path
from . import views
from main_app import views as main_views

# app_name='organization'
urlpatterns = [
    path('create-internship/', views.create_internship, name='create_internship'),  # For posting an internship
    path('view-internships/', views.view_internships, name='view_internships'),
    path('edit-internship/<int:internship_id>/', views.edit_internship, name='edit_internship'),
    path('deleted-internships/', views.view_deleted_internships, name='view_deleted_internships'),
    path('recover_internship/<int:pk>/', views.recover_internship, name='recover_internship'),
    path('view-deleted-internships/', views.view_deleted_internships, name='view_deleted_internships'),
    path('confirm-delete/<int:internship_id>/', views.confirm_delete_internship, name='confirm_delete_internship'),
    path('view-rejected-internships/', views.view_rejected_internships, name='view_rejected_internships'),
    path('inbox/', views.inbox, name='inbox'),
    path('inbox/<int:organization_id>/', views.inbox, name='inbox'),
    path('edit_profile/', views.edit_profile, name='edit_profile'),
    path('manage-applications/', views.manage_applications, name='manage_applications'),
    path('review-application/<int:application_id>/', views.review_application, name='review_application'),
    path('create-workshop/', views.create_workshop, name='create_workshop'),
    path('view-workshops/', views.view_workshops, name='view_workshops'),
    path('edit-workshop/<int:workshop_id>/', views.edit_workshop, name='edit_workshop'),
    path('delete-workshop/<int:id>/', views.delete_workshop, name='delete_workshop'),
    path('view-deleted-workshops/', views.view_deleted_workshops, name='view_deleted_workshops'),
    path('confirm-delete-workshop/<int:workshop_id>/', views.confirm_delete_workshop, name='confirm_delete_workshop'),
    path('recover-workshop/<int:pk>/', views.recover_workshop, name='recover_workshop'),
    path('view-rejected-workshop/', views.view_rejected_workshop, name='view_rejected_workshop'),
    path('approved-internships/',views.approved_internship_applicants, name='approved_internships'),
    path('approved-workshops/', views.approved_workshop_applicants, name='approved_workshops'),
    path('manage_tipstricks/',views. manage_tipstricks, name='manage_tipstricks'),
    path('add_questionnaire/', views.add_questionnaire, name='add_questionnaire'),
    path('add_resource/',views. add_resource, name='add_resource'),
    path('delete_questionnaire/<int:q_id>/', views.delete_questionnaire, name='delete_questionnaire'),
    path('delete_resource/<int:r_id>/', views.delete_resource, name='delete_resource'),
]

