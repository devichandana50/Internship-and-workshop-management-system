from django.shortcuts import render
from organization.models import Internship, Workshop  
from django.db.models import Q
from datetime import datetime, date  # Import date to check deadlines

def student_home(request):
    query = request.GET.get('q', '')  

    # Fetch approved internships that are not deleted and have a future or current deadline
    internships = Internship.objects.filter(
        status='approved', 
        is_deleted=False,
        deadline__gte=date.today()  # Only future or current internships
    ).select_related('organization')

    # Fetch approved workshops that are not deleted and are future workshops
    workshops = Workshop.objects.filter(
        status='approved', 
        is_deleted=False,
        date__gte=datetime.now()  # Only future workshops
    )

    # Apply search functionality if a query is provided for internships
    if query:
        internships = internships.filter(
            Q(title__icontains=query) | 
            Q(description__icontains=query) | 
            Q(keywords__icontains=query) |
            Q(organization__company_name__icontains=query)  # Include company name in search
        )
        workshops = workshops.filter(
            Q(title__icontains=query) |
            Q(keywords__icontains=query) |
            Q(description__icontains=query) |
            Q(location__icontains=query)  # Include location in search for workshops
        )
    else:
        # If there's no query, ensure search box resets by removing 'query' from context
        query = ''

    context = {
        'internships': internships,
        'workshops': workshops,
        'query': query,  # Keep the search query for pre-filling the search box
    }
    return render(request, 'student/student_home.html', context)

from django.shortcuts import render, get_object_or_404
from organization.models import Internship
from datetime import date

def internship_detail(request, pk):
    """
    Renders the detailed view of a specific internship.
    Includes a disabled "Apply Now" button if the deadline has passed.
    """
    internship = get_object_or_404(Internship, pk=pk, status='approved', is_deleted=False)  # Fetch the internship
    is_deadline_passed = date.today() > internship.deadline  # Check if the deadline has passed

    context = {
        'internship': internship,
        'is_deadline_passed': is_deadline_passed,
    }
    return render(request, 'student/internship_detail.html', context)

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from main_app.models import CustomStudent
from organization.models import Internship, Message
from .models import Application
from .forms import ApplicationForm

def apply_for_internship(request, internship_id):
    internship = get_object_or_404(Internship, id=internship_id)

    if 'user_id' not in request.session:
        messages.error(request, "You must be logged in to access this page.")
        return redirect('main_app:login')

    student = CustomStudent.objects.get(id=request.session['user_id'])

    # Check if the student has already applied for this internship version
    if Application.objects.filter(student=student, internship=internship, version=internship.version).exists():
        messages.error(request, "You have already applied for this internship.")
        return redirect('student_home')

    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES, student=student, internship=internship)
        if form.is_valid():
            application = form.save(commit=False)
            application.student = student
            application.internship = internship
            application.version = internship.version  
            
            # FIX: Always set is_paid to False initially for paid internships
            application.is_paid = False if not internship.is_free else True  
            application.save()

            # Notify the organization
            Message.objects.create(
                organization=internship.organization,
                subject=f"New Application for {internship.title}",
                body=f"Student {student.username} has applied for the internship {internship.title}."
            )

            # Redirect to payment page if the internship requires payment
            if not internship.is_free:
                return redirect('payment_page', id=application.id, payment_type='internship')

            messages.success(request, "Application submitted successfully!")
            return redirect('student_home')

    else:
        form = ApplicationForm(initial={'name': student.username, 'email': student.email}, student=student, internship=internship)

    return render(request, 'student/apply_for_internship.html', {
        'form': form,
        'internship': internship,
    })

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from student.models import StudentMessage, WorkshopApplicant, Experience, Resource  # Import Experience and Resource models
from .forms import CustomStudentForm
from main_app.models import CustomStudent
from organization.models import Workshop
from .models import Application  # Ensure this is correctly imported if used

def profile_view(request):
    if 'user_id' not in request.session:
        messages.error(request, "You must be logged in to access this page.")
        return redirect('main_app:login')

    student = get_object_or_404(CustomStudent, id=request.session['user_id'])

    # Fetch all inbox messages for the student
    inbox_messages = StudentMessage.objects.filter(student=student)

    # Fetch unread messages count for the notification badge
    unread_count = inbox_messages.filter(is_read=False).count()

    # Fetch applied internships
    applied_internships = Application.objects.filter(student=student).select_related('internship').order_by('applied_at')

    # Fetch applied workshops from WorkshopApplicant model
    applied_workshops = WorkshopApplicant.objects.filter(student=student).select_related('workshop').order_by('applied_at')

    # Fetch only admin-approved and not-deleted experiences
    my_experiences = Experience.objects.filter(student=student, is_approved=True, is_deleted=False)

    # Fetch only admin-approved and not-deleted resources (videos & articles)
    my_resources = Resource.objects.filter(student=student, is_approved=True, is_deleted=False)


    # Handle form submission for profile update
    if request.method == 'POST':
        form = CustomStudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('profile')
        else:
            messages.error(request, 'There was an error updating your profile. Please check the form.')
    else:
        form = CustomStudentForm(instance=student)

    context = {
        'form': form,
        'messages': inbox_messages,
        'unread_count': unread_count,
        'applied_internships': applied_internships,
        'applied_workshops': applied_workshops,
        'today': now().date(), 
        'my_experiences': my_experiences,  # Adding experiences to context
        'my_resources': my_resources,  # Adding resources to context
    }

    return render(request, 'student/profile.html', context)


from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

@csrf_exempt
def mark_messages_read(request):
    if request.method == "POST":
        if 'user_id' in request.session:
            student = get_object_or_404(CustomStudent, id=request.session['user_id'])
            StudentMessage.objects.filter(student=student, is_read=False).update(is_read=True)
            return JsonResponse({"success": True})
    return JsonResponse({"success": False}, status=400)


from django.shortcuts import render, get_object_or_404
from .models import Application

def view_application(request, application_id):
    application = get_object_or_404(Application, id=application_id)

    context = {
        'application': application,
    }
    return render(request, 'student/view_application.html', context)
from django.shortcuts import render
from organization.models import Workshop
from django.utils import timezone

def workshop_details(request, workshop_id):
    # Fetch the workshop from the database
    workshop = Workshop.objects.get(id=workshop_id)
    
    # Check if the workshop has passed the registration deadline
    is_deadline_passed = workshop.date < timezone.now().date()

    # Pass the workshop and deadline status to the template
    context = {
        'workshop': workshop,
        'is_deadline_passed': is_deadline_passed,
    }
    return render(request, 'student/workshop_details.html', context)

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from organization.models import Workshop
from .models import Application
from main_app.models import CustomStudent  # Assuming you need student info here

def payment_page(request, id, payment_type):
    """
    Handles payment for both internships and workshops.
    """
    if payment_type == 'internship':
        application = get_object_or_404(Application, id=id)

        # Ensure that only unpaid applications reach this page
        if application.is_paid:
            messages.info(request, "Payment has already been completed for this application.")
            return redirect('student_home')

        if request.method == 'POST':
            # Simulate payment processing
            application.is_paid = True
            application.save()

            messages.success(request, "Payment completed successfully! Your application is now fully submitted.")
            return redirect('student_home')

        return render(request, 'student/payment_page.html', {
            'application': application,
            'internship': application.internship,
            'payment_type': payment_type,
        })

    elif payment_type == 'workshop':
        # Fetch the workshop registration (workshop_id passed instead of application_id)
        workshop = get_object_or_404(Workshop, id=id)

        # Ensure the user is logged in using session user_id
        if 'user_id' not in request.session:
            messages.error(request, "You must be logged in to complete the payment.")
            return redirect('main_app:login')

        # Get the logged-in student using the user_id from session
        student = get_object_or_404(CustomStudent, id=request.session['user_id'])

        # Ensure the user hasn't already paid (workshop registration)
        existing_application = WorkshopApplicant.objects.filter(student=student, workshop=workshop).first()
        
        if existing_application:
            if existing_application.is_paid:
                messages.info(request, "You have already completed payment and are registered for this workshop.")
                return redirect('student_home')

            # If the student is not yet paid, proceed to payment
            if request.method == 'POST':
                # Simulate payment processing (integrate with a real payment gateway)
                existing_application.is_paid = True
                existing_application.save()

                # Add student to workshop participants after payment
                workshop.participants.add(student)

                messages.success(request, "Payment completed successfully! You are now registered for the workshop.")
                return redirect('student_home')

        else:
            # If the student doesn't have a valid application for this workshop
            messages.error(request, "No registration found for this workshop.")
            return redirect('student_home')

        return render(request, 'student/payment_page.html', {
            'workshop': workshop,
            'payment_type': payment_type,
        })

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from organization.models import Workshop
from main_app.models import CustomStudent
from .models import WorkshopApplicant  # Import the WorkshopApplicant model

def register_for_workshop(request, workshop_id):
    workshop = get_object_or_404(Workshop, id=workshop_id)

    # Ensure the user is logged in
    if 'user_id' not in request.session:
        messages.error(request, "You must be logged in to register for a workshop.")
        return redirect('main_app:login')  # Redirect to the login page

    # Get the logged-in student
    student = get_object_or_404(CustomStudent, id=request.session['user_id'])

    # Check if the student has previously applied and canceled the application
    existing_application = WorkshopApplicant.objects.filter(student=student, workshop=workshop).first()

    if existing_application:
        if existing_application.status == 'applied':
            messages.warning(request, "You have already applied for this workshop.")
            return redirect('student_home')  # Redirect to student home

        elif existing_application.status == 'canceled':
            # If the previous registration was canceled, allow them to re-register
            existing_application.status = 'applied'
            existing_application.save()

            # Add the student back to the participants
            workshop.participants.add(student)

            messages.success(request, "You have successfully re-registered for this workshop!")

        else:
            messages.warning(request, "You are already registered for this workshop.")
            return redirect('student_home')  # Redirect to student home

    else:
        # If no previous application, create a new one
        WorkshopApplicant.objects.create(
            student=student,
            workshop=workshop,
            name=student.username,  # Corrected: Fetch username from student instance
            email=student.email,    # Corrected: Fetch email from student instance
            is_paid=False  # Default: Not paid
        )

        # If the workshop is not free, redirect to the payment page
        if workshop.fees and workshop.fees > 0:
            return redirect('payment_page', id=workshop.id, payment_type='workshop')

        # Otherwise, directly register the student as a participant for free workshops
        workshop.participants.add(student)
        messages.success(request, "You have successfully registered for the workshop!")

    return redirect('student_home')  # Redirect after successful registration or update


from django.utils.timezone import now
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from organization.models import Workshop
from .models import WorkshopApplicant

def cancel_workshop_registration(request, workshop_id):
    if 'user_id' not in request.session:
        messages.error(request, "You must be logged in to cancel registration.")
        return redirect('main_app:login')

    student_id = request.session['user_id']
    workshop = get_object_or_404(Workshop, id=workshop_id)

    # Ensure cancellation is only possible before the workshop date
    if workshop.date < now().date():
        messages.error(request, "You cannot cancel this workshop as the date has passed.")
        return redirect('student_home')

    # Get the student's application
    application = WorkshopApplicant.objects.filter(student_id=student_id, workshop=workshop).first()

    if application:
        # Update status instead of deleting
        application.status = 'canceled'
        application.save()

        # Remove student from workshop participants list
        workshop.participants.remove(application.student)

        messages.success(request, "Your registration has been canceled.")
    else:
        messages.error(request, "You are not registered for this workshop.")

    return redirect('student_home')

from django.shortcuts import render, get_object_or_404
from organization.models import Workshop

def view_workshop_details(request, workshop_id):
    workshop = get_object_or_404(Workshop, id=workshop_id)
    return render(request, 'student/view_workshop_details.html', {'workshop': workshop})

from django.shortcuts import render
from .models import Experience, Resource, Questionnaire

def tips_tricks_page(request):
    experiences = Experience.objects.filter(is_approved=True, is_deleted=False)
    videos_articles = Resource.objects.filter(is_approved=True, is_deleted=False)
    questionnaires = Questionnaire.objects.filter(is_approved=True, is_deleted=False)

    return render(request, 'student/tips_tricks_page.html', {
        'experiences': experiences,
        'videos_articles': videos_articles,
        'questionnaires': questionnaires
    })
from django.utils.timezone import now
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Experience, Resource
from main_app.models import CustomStudent

def add_experience(request):
    """ Handles adding a new experience """
    if not request.session.get('user_id'):
        messages.error(request, "You must be logged in to add an experience.")
        return redirect('main_app:login')

    student = get_object_or_404(CustomStudent, id=request.session['user_id'])

    if request.method == "POST":
        role = request.POST.get("role", "").strip()
        description = request.POST.get("description", "").strip()

        if not role or not description:
            messages.error(request, "Role and description cannot be empty.")
            return redirect('add_experience')  # Ensure user stays on form page if there's an error

        Experience.objects.create(
            student=student,
            role=role,
            description=description,
            date_posted=now(),
            is_approved=False,  # Requires admin approval
            is_deleted=False
        )

        messages.success(request, "Your experience has been submitted for approval.")
        return redirect('tips_tricks_page')  # Redirect back to main page after submission

    return render(request, "student/add_experience.html")  # Ensure form page is rendered


def add_video_article(request):
    """ Handles adding a new video or article """
    if not request.session.get('user_id'):
        messages.error(request, "You must be logged in to add a video or article.")
        return redirect('main_app:login')

    student = get_object_or_404(CustomStudent, id=request.session['user_id'])

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        url = request.POST.get("url", "").strip()
        category = request.POST.get("category", "").strip()

        if not title or not url or category not in ["Video", "Article"]:
            messages.error(request, "Please provide a valid title, URL, and category.")
            return redirect('add_resource')  # Keep the user on the form if there's an error

        Resource.objects.create(
            student=student,
            title=title,
            url=url,
            category=category,
            date_posted=now(),
            is_approved=False,  # Requires admin approval
            is_deleted=False
        )

        messages.success(request, "Your video/article has been submitted for approval.")
        return redirect('tips_tricks_page')  # Redirect to main page after successful submission

    return render(request, "student/add_resource.html")  # Ensure form page is rendered
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Experience

def upvote_experience(request, experience_id):
    """ Handles upvoting an experience """
    if request.method == "POST":
        experience = get_object_or_404(Experience, id=experience_id)

        # Increase upvote count
        experience.upvotes += 1
        experience.save()

        return JsonResponse({"success": True, "upvotes": experience.upvotes})

    return JsonResponse({"success": False}, status=400)
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Resource  # Adjust based on your model

@csrf_exempt  # Remove this if using CSRF token
def delete_post(request, post_id):
    if request.method == "DELETE":
        try:
            post = Resource.objects.get(id=post_id)
            post.delete()
            return JsonResponse({"success": True})
        except Resource.DoesNotExist:
            return JsonResponse({"success": False, "error": "Post not found"})
    return JsonResponse({"success": False, "error": "Invalid request"})
@csrf_exempt
def delete_experience(request, experience_id):
    if request.method == "DELETE":
        try:
            experience = Experience.objects.get(id=experience_id)
            experience.delete()
            return JsonResponse({"success": True})
        except Experience.DoesNotExist:
            return JsonResponse({"success": False, "error": "Experience not found"}, status=404)
    return JsonResponse({"success": False, "error": "Invalid request"}, status=400)

