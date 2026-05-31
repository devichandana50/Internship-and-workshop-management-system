# Create your views here.
from django.shortcuts import render
from django.shortcuts import render, redirect, get_object_or_404
from main_app.models import CustomOrganization
from django.contrib import messages

def manage_organizations(request):
    organizations = CustomOrganization.objects.all().order_by('id')
    return render(request, 'admin_app/manage_organizations.html', {'organizations': organizations})

def block_organization(request, org_id):
    organization = get_object_or_404(CustomOrganization, id=org_id)
    organization.is_active = False  # Assuming you add `is_active` field
    organization.save()
    messages.success(request, f"Organization '{organization.company_name}' has been blocked.")
    return redirect('admin_app:manage_organizations')

def unblock_organization(request, org_id):
    organization = get_object_or_404(CustomOrganization, id=org_id)
    organization.is_active = True  # Assuming you add `is_active` field
    organization.save()
    messages.success(request, f"Organization '{organization.company_name}' has been unblocked.")
    return redirect('admin_app:manage_organizations')

# admin_app/views.py
from django.shortcuts import render, get_object_or_404, redirect
from organization.models import Internship
from django.contrib import messages

def manage_internship_posts(request):
    internships = Internship.objects.filter(is_deleted=False)
    return render(request, 'admin_app/manage_internship_posts.html', {'internships': internships})

def view_internship(request, internship_id):
    internship = get_object_or_404(Internship, id=internship_id)
    return render(request, 'admin_app/view_internship.html', {'internship': internship})

from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from organization.models import Internship, Message

def update_internship_status(request, internship_id, new_status):
    internship = get_object_or_404(Internship, id=internship_id)
    organization = internship.organization
    # Update the internship status
    internship.status = new_status
    internship.save()
    # Prepare a message for the organization
    if new_status == 'approved':
        subject = "Internship Approved"
        body = (
            f"Dear {organization.company_name},\n\n"
            f"Your internship post '{internship.title}' has been approved. "
            f"It is now visible to students on the platform.\n\n"
            f"Thank you for contributing to the student community."
        )
    elif new_status == 'rejected':
        subject = "Internship Rejected"
        body = (
            f"Dear {organization.company_name},\n\n"
            f"Your internship post '{internship.title}' has been rejected. "
            f"Please review the post and submit it again if needed.\n\n"
            f"Thank you for your understanding."
        )
    else:
        subject = "Internship Status Updated"
        body = f"Dear {organization.company_name},\n\nYour internship post '{internship.title}' status has been updated."

    # Save the message
    Message.objects.create(
        organization=organization,
        subject=subject,
        body=body
    )
    # Notify the admin
    messages.success(request, f"The internship '{internship.title}' has been {new_status}.")
    return redirect('admin_app:manage_internship_posts')

# admin_app/views.py
from django.shortcuts import render, redirect
from main_app.models import CustomStudent
from django.contrib import messages

def manage_student(request):
    # Fetch all students
    students = CustomStudent.objects.all().order_by('id')
    return render(request, 'admin_app/manage_student.html', {'students': students})

def toggle_block_student(request, student_id):
    # Get the student instance
    student = CustomStudent.objects.get(id=student_id)
    # Toggle the blocked status
    student.is_blocked = not student.is_blocked
    student.save()
    status = "blocked" if student.is_blocked else "unblocked"
    messages.success(request, f"Student {student.username} has been {status}.")
    return redirect('admin_app:manage_student')  # Replace with your URL name for manage_students

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from organization.models import Workshop  # Import the Workshop model

def manage_workshop_posts(request):
    workshops = Workshop.objects.filter(is_deleted=False)  # Exclude deleted workshops
    return render(request, 'admin_app/manage_workshop_posts.html', {'workshops': workshops})

from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from organization.models import Workshop, Message

def update_workshop_status(request, workshop_id, new_status):
    workshop = get_object_or_404(Workshop, id=workshop_id)
    organization = workshop.organization

    # Update the workshop status
    workshop.status = new_status
    workshop.save()

    # Prepare a message for the organization
    if new_status == 'approved':
        subject = "Workshop Approved"
        body = (
            f"Dear {organization.company_name},\n\n"
            f"Your workshop '{workshop.title}' has been approved. "
            f"It is now visible to students on the platform.\n\n"
            f"Thank you for contributing to the student community."
        )
    elif new_status == 'rejected':
        subject = "Workshop Rejected"
        body = (
            f"Dear {organization.company_name},\n\n"
            f"Your workshop '{workshop.title}' has been rejected. "
            f"Please review the post and submit it again if needed.\n\n"
            f"Thank you for your understanding."
        )
    else:
        subject = "Workshop Status Updated"
        body = f"Dear {organization.company_name},\n\nYour workshop '{workshop.title}' status has been updated."

    # Save the message
    Message.objects.create(
        organization=organization,
        subject=subject,
        body=body
    )

    # Notify the admin
    messages.success(request, f"The workshop '{workshop.title}' has been {new_status}.")
    return redirect('admin_app:manage_workshop_posts')

def view_workshop(request, workshop_id):
    workshop = get_object_or_404(Workshop, id=workshop_id)
    return render(request, 'admin_app/view_workshop.html', {'workshop': workshop})

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from student.models import Questionnaire, Resource, Experience

def manage_tips(request):
    """View to display only active (not deleted) Questionnaires, Resources, and Experiences."""
    questionnaires = Questionnaire.objects.filter(is_deleted=False)
    resources = Resource.objects.filter(is_deleted=False)
    experiences = Experience.objects.filter(is_deleted=False)

    return render(request, 'admin_app/manage_tips.html', {
        'questionnaires': questionnaires,
        'resources': resources,
        'experiences': experiences
    })

def approve_questionnaire(request, q_id):
    """Approve a questionnaire."""
    questionnaire = get_object_or_404(Questionnaire, id=q_id)
    questionnaire.is_approved = True
    questionnaire.save()
    messages.success(request, "Questionnaire approved successfully.")
    return redirect('admin_app:manage_tips')

def reject_questionnaire(request, q_id):
    """Reject a questionnaire (set is_approved=False)."""
    questionnaire = get_object_or_404(Questionnaire, id=q_id)
    questionnaire.is_approved = False
    questionnaire.save()
    messages.success(request, "Questionnaire rejected.")
    return redirect('admin_app:manage_tips')

def delete_questionnaire(request, q_id):
    """Delete a questionnaire."""
    questionnaire = get_object_or_404(Questionnaire, id=q_id)
    questionnaire.delete()
    messages.success(request, "Questionnaire deleted.")
    return redirect('admin_app:manage_tips')

def approve_resource(request, r_id):
    """Approve a resource (Video/Article)."""
    resource = get_object_or_404(Resource, id=r_id)
    resource.is_approved = True
    resource.save()
    messages.success(request, "Resource approved successfully.")
    return redirect('admin_app:manage_tips')

def reject_resource(request, r_id):
    """Reject a resource."""
    resource = get_object_or_404(Resource, id=r_id)
    resource.is_approved = False
    resource.save()
    messages.success(request, "Resource rejected.")
    return redirect('admin_app:manage_tips')

def delete_resource(request, r_id):
    """Delete a resource."""
    resource = get_object_or_404(Resource, id=r_id)
    resource.delete()
    messages.success(request, "Resource deleted.")
    return redirect('admin_app:manage_tips')

def approve_experience(request, e_id):
    """Approve a user experience."""
    experience = get_object_or_404(Experience, id=e_id)
    experience.is_approved = True
    experience.save()
    messages.success(request, "User experience approved successfully.")
    return redirect('admin_app:manage_tips')

def reject_experience(request, e_id):
    """Reject a user experience."""
    experience = get_object_or_404(Experience, id=e_id)
    experience.is_approved = False
    experience.save()
    messages.success(request, "User experience rejected.")
    return redirect('admin_app:manage_tips')

def delete_experience(request, e_id):
    """Delete a user experience."""
    experience = get_object_or_404(Experience, id=e_id)
    experience.delete()
    messages.success(request, "User experience deleted.")
    return redirect('admin_app:manage_tips')

from django.shortcuts import render, redirect
from django.db.models import Sum
from organization.models import Internship, Workshop
from main_app.models import CustomOrganization, CustomStudent
from student.models import Application, WorkshopApplicant
from django.utils.timezone import now, make_aware
from datetime import datetime, timedelta
from django.contrib import messages

def generate_report(request):
    time_period = request.GET.get('time_period', 'since_start')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    filters = {}
    valid_range = True

    if time_period == '1_month':
        start_date = now() - timedelta(days=30)

    elif time_period == '1_year':
        start_date = now() - timedelta(days=365)

    elif time_period == 'custom':
        try:
            if start_date:
                start_date = make_aware(datetime.strptime(start_date, "%Y-%m-%d"))
            if end_date:
                end_date = make_aware(datetime.strptime(end_date, "%Y-%m-%d"))

            # Validation: Start date should not be after end date
            if start_date and end_date and start_date > end_date:
                messages.error(request, "Start date cannot be after end date.")
                valid_range = False

            # Validation: End date should not be in the future
            if end_date and end_date > now():
                messages.error(request, "End date cannot be in the future.")
                valid_range = False

        except ValueError:
            messages.error(request, "Invalid date format. Please use YYYY-MM-DD.")
            valid_range = False

        if not valid_range:
            return redirect('admin_app:admin_reports')  # Make sure this name matches your URL name

    # Build filters if dates exist
    if time_period != "since_start":
        if start_date:
            filters['created_at__gte'] = start_date
        if end_date:
            filters['created_at__lte'] = end_date

    # Filter data
    internships = Internship.objects.filter(**filters) if filters else Internship.objects.all()
    workshops = Workshop.objects.filter(**filters) if filters else Workshop.objects.all()
    organizations = CustomOrganization.objects.filter(**filters) if filters else CustomOrganization.objects.all()
    students = CustomStudent.objects.filter(**filters) if filters else CustomStudent.objects.all()
    applicants = Application.objects.filter(**filters) if filters else Application.objects.all()
    workshop_applicants = WorkshopApplicant.objects.filter(**filters) if filters else WorkshopApplicant.objects.all()

    # Revenue calculations
    internship_revenue = (
        Application.objects.filter(is_paid=True, **filters)
        .aggregate(total=Sum('internship__amount'))['total'] or 0
    )
    workshop_revenue = (
        WorkshopApplicant.objects.filter(is_paid=True, **filters)
        .aggregate(total=Sum('workshop__fees'))['total'] or 0
    )
    total_revenue = internship_revenue + workshop_revenue

    context = {
        'approved_internships': internships.count(),
        'approved_workshops': workshops.count(),
        'registered_organizations': organizations.count(),
        'registered_student': students.count(),
        'total_applicants': applicants.count(),
        'workshop_applicant': workshop_applicants.count(),
        'total_revenue': total_revenue,
        'time_period': time_period,
        'start_date': start_date.strftime("%Y-%m-%d") if start_date else '',
        'end_date': end_date.strftime("%Y-%m-%d") if end_date else '',
    }

    return render(request, 'admin_app/admin_reports.html', context)

from django.shortcuts import render
from django.db.models import Sum
from datetime import datetime
from organization.models import Internship, Workshop
from main_app.models import CustomOrganization
from student.models import Application, WorkshopApplicant

def revenue_report(request):
    # Fetch the time period from URL parameters
    time_period = request.GET.get('time_period', 'since_start')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    filters = {}
    if time_period != 'since_start':
        try:
            if start_date:
                start_date = datetime.strptime(start_date, "%Y-%m-%d")
                filters['created_at__gte'] = start_date
            if end_date:
                end_date = datetime.strptime(end_date, "%Y-%m-%d")
                filters['created_at__lte'] = end_date
        except ValueError:
            start_date, end_date = None, None

    # **Total Internship Revenue**
    internship_revenue = (
        Application.objects.filter(is_paid=True, **filters)
        .aggregate(total=Sum('internship__amount'))['total'] or 0
    )

    # **Total Workshop Revenue**
    workshop_revenue = (
        WorkshopApplicant.objects.filter(is_paid=True, **filters)
        .aggregate(total=Sum('workshop__fees'))['total'] or 0
    )

    # **Revenue by Each Organization - Internships (WITH FILTERS)**
    internship_revenue_by_org = (
        Application.objects.filter(is_paid=True, **filters)
        .values('internship__organization__company_name')
        .annotate(total=Sum('internship__amount'))
        .order_by('-total')
    )

    # **Revenue by Each Organization - Workshops (WITH FILTERS)**
    workshop_revenue_by_org = (
        WorkshopApplicant.objects.filter(is_paid=True, **filters)
        .values('workshop__organization__company_name')
        .annotate(total=Sum('workshop__fees'))
        .order_by('-total')
    )

    context = {
        'internship_revenue': internship_revenue,
        'workshop_revenue': workshop_revenue,
        'internship_revenue_by_org': internship_revenue_by_org,
        'workshop_revenue_by_org': workshop_revenue_by_org,
        'time_period': time_period,
        'start_date': start_date.strftime("%Y-%m-%d") if start_date else '',
        'end_date': end_date.strftime("%Y-%m-%d") if end_date else '',
    }

    return render(request, 'admin_app/revenue.html', context)


from django.shortcuts import render
from django.utils.timezone import now
from datetime import datetime, timedelta
from main_app.models import CustomOrganization

def registered_organizations(request):
    # Get time period filter from request
    time_period = request.GET.get('time_period', 'since_start')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    filters = {}
    
    if time_period == "1_month":
        start_date = now() - timedelta(days=30)
    elif time_period == "1_year":
        start_date = now() - timedelta(days=365)
    elif time_period == "custom":
        try:
            if start_date:
                start_date = datetime.strptime(start_date, "%Y-%m-%d")
            if end_date:
                end_date = datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            start_date, end_date = None, None

    # Apply filters
    if time_period != "since_start":
        if start_date:
            filters["created_at__gte"] = start_date
        if end_date:
            filters["created_at__lte"] = end_date

    organizations = CustomOrganization.objects.filter(**filters).order_by('id')

    context = {
        'organizations': organizations,
        'time_period': time_period,
        'start_date': start_date.strftime("%Y-%m-%d") if start_date else '',
        'end_date': end_date.strftime("%Y-%m-%d") if end_date else '',
    }

    return render(request, 'admin_app/organizations.html', context)
