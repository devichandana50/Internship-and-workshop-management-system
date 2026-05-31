from django.urls import path
from . import views

urlpatterns = [
    path('', views.student_home, name='student_home'),
    path('internship/<int:pk>/', views.internship_detail, name='internship_detail'),  # Detail view
    path('profile/', views.profile_view, name='profile'),
    path('mark-messages-read/',views.mark_messages_read, name='mark_messages_read'),
    path('application/<int:application_id>/', views.view_application, name='view_application'),
    path('apply/<int:internship_id>/', views.apply_for_internship, name='apply_for_internship'),
    # path('payment/<int:id>/<str:payment_type>/', views.payment_page, name='payment_page'),
    path('workshop/<int:workshop_id>/', views.workshop_details, name='workshop_details'),
    path('student/workshop/register/<int:workshop_id>/', views.register_for_workshop, name='register_for_workshop'),
    # URL for handling the payment page (internship or workshop)
    path('student/payment/<int:id>/<str:payment_type>/', views.payment_page, name='payment_page'),
    path('workshop/<int:workshop_id>/cancel/', views.cancel_workshop_registration, name='cancel_workshop_registration'),
    path('workshop/<int:workshop_id>/', views.view_workshop_details, name='view_workshop_details'),
    path('tips-tricks/', views.tips_tricks_page, name='tips_tricks_page'),
    path('add-experience/', views.add_experience, name='add_experience'),
    path('add-video-article/',views. add_video_article, name='add_resource'),  # Ensure name is correct
    path('upvote-experience/<int:experience_id>/', views.upvote_experience, name='upvote_experience'),
    path("delete_post/<int:post_id>/", views.delete_post, name="delete_post"),
    path("delete_experience/<int:experience_id>/", views.delete_experience, name="delete_experience"), 
]
