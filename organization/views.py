from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import InternshipForm
from main_app.models import CustomOrganization
from .models import Internship

def create_internship(request):
    if request.method == 'POST':
        form = InternshipForm(request.POST, request.FILES)
        
        if form.is_valid():
            # Get the organization ID from session (or user)
            organization_id = request.session.get('organization_id')
            if not organization_id:
                messages.error(request, "Organization not found.")
                return redirect('main_app:login')  # Redirect to login or another appropriate page
                
            organization = CustomOrganization.objects.get(id=organization_id)
            
            # Check if a soft-deleted internship with the same title exists for this organization
            existing_internship = Internship.objects.filter(
                organization=organization,
                title=form.cleaned_data['title'],
                is_deleted=True  # Check for soft-deleted internships
            ).first()

            if existing_internship and 'confirm_restore' not in request.POST:
                # Prompt user to confirm restoration
                return render(request, 'organization/confirm_restore.html', {
                    'existing_internship': existing_internship,
                    'form': form
                })

            if existing_internship and 'confirm_restore' in request.POST:
                # Restore the deleted internship
                existing_internship.is_deleted = False
                existing_internship.status = 'pending'  # Reset status for review
                existing_internship.version += 1  # Increment version on restore
                existing_internship.save()
                messages.success(request, f"Internship '{existing_internship.title}' has been restored successfully.")
            else:
                # Create a new internship if no matching soft-deleted internship is found
                internship = form.save(commit=False)
                internship.organization = organization  # Ensure the correct organization is assigned
                internship.version = 1  # Ensure version starts at 1 for a new internship
                internship.status = 'pending'  # Set status to pending for approval
                internship.save()
                messages.success(request, 'Internship created successfully!')

            return redirect('main_app:organization_dashboard')  # Adjust to your dashboard view
    else:
        form = InternshipForm()

    return render(request, 'organization/create_internship.html', {'form': form})


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Internship
from .forms import InternshipForm
from django.http import Http404

# View for displaying all internships of the logged-in organization
def view_internships(request):
    organization_id = request.session.get('organization_id')
    if not organization_id:
        return redirect('main_app:login')
    
    organization = CustomOrganization.objects.get(id=organization_id)
    
    # Fetch internships posted by the organization
    internships = Internship.objects.filter(
    organization=organization,
    is_deleted=False,
    status__in=['approved', 'pending']
).order_by('updated_at') 
    
    return render(request, 'organization/view_internships.html', {'internships': internships})

# View for editing an internship
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Internship
from .forms import InternshipForm

def edit_internship(request, internship_id):
    internship = get_object_or_404(Internship, id=internship_id)

    if request.method == "POST":
        form = InternshipForm(request.POST, request.FILES, instance=internship)
        if form.is_valid():
            internship.status = 'pending'  # Mark as pending for review
            internship.save()  # Triggers version update if needed
            messages.success(request, f"Internship updated successfully! New Version: {internship.version}")
            return redirect('view_internships')  # Redirect to internship list
    else:
        form = InternshipForm(instance=internship)
        internship.start_date = internship.start_date.strftime('%Y-%m-%d') if internship.start_date else ''
        internship.deadline = internship.deadline.strftime('%Y-%m-%d') if internship.deadline else ''
        # return render(request, 'edit_internship.html', {'internship': internship})

    return render(request, 'organization/edit_internship.html', {'form': form, 'internship': internship})

from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from .models import Internship

# View for deleting an internship (soft delete)
def delete_internship(request, id):
    # Get the internship object, only if it belongs to the current user's organization
    internship = get_object_or_404(Internship, id=id, organization=request.user.customorganization)

    # Check if the internship is already deleted (is_deleted=True)
    if internship.is_deleted:
        messages.warning(request, "This internship has already been deleted.")
        return redirect('view_internships')

    # Soft delete the internship (mark is_deleted=True)
    internship.is_deleted = True
    internship.status = 'pending'
    internship.save()

    # Success message
    messages.success(request, "Internship deleted successfully.")
    return redirect('view_internships')

# View to show all deleted internships
def view_deleted_internships(request):
    organization_id = request.session.get('organization_id')
    if not organization_id:
        return redirect('main_app:login')  # Redirect to login if the organization is not identified

    # Get the organization object
    organization = get_object_or_404(CustomOrganization, id=organization_id)

    # Filter deleted internships belonging to the logged-in organization
    deleted_internships = Internship.objects.filter(
        organization=organization,
        is_deleted=True
    )

    return render(request, 'organization/view_deleted_internships.html', {
        'deleted_internships': deleted_internships
    })

# View to confirm internship deletion
def confirm_delete_internship(request, internship_id):
    # Retrieve the internship object, ensuring it's not already deleted
    internship = get_object_or_404(Internship, id=internship_id, is_deleted=False)

    if request.method == 'POST':
        # Mark the internship as deleted (soft delete)
        internship.is_deleted = True
        internship.status = 'pending'
        internship.save()

        # Success message and redirect to the internships view
        messages.success(request, "Internship deleted successfully.")
        return redirect('view_internships')

    # Render the confirmation page
    return render(request, 'organization/confirm_delete_internship.html', {'internship': internship})

# View to recover a deleted internship
def recover_internship(request, pk):
    # Get the internship object that belongs to the current user's organization and is marked as deleted
    internship = get_object_or_404(Internship, pk=pk)

    # Only recover if the internship is marked as deleted
    if internship.is_deleted:
        # Mark the internship as not deleted (recover it)
        internship.is_deleted = False
        internship.status='pending'
        internship.save()

        # Success message
        messages.success(request, "Internship recovered successfully.")

    # Redirect to the list of deleted internships
    return redirect('view_deleted_internships')

from django.shortcuts import render, get_object_or_404, redirect
from .models import Internship, CustomOrganization
def view_rejected_internships(request):
    organization_id = request.session.get('organization_id')
    if not organization_id:
        return redirect('main_app:login')  # Redirect to login if the organization is not identified

    # Fetch the organization using the session's organization_id
    organization = get_object_or_404(CustomOrganization, id=organization_id)

    # Fetch only rejected internships
    rejected_internships = Internship.objects.filter(
        organization=organization,
        is_deleted=False,
        status='rejected'  # Filter for rejected internships
    )

    return render(request, 'organization/view_rejected_internships.html', {
        'rejected_internships': rejected_internships
    })
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from .models import Message
from main_app.models import CustomOrganization

# View for organization dashboard
def organization_dashboard(request):
    """
    Dashboard for the organization.
    Displays a count of unread messages.
    """
    if not hasattr(request.user, 'customorganization'):
        return HttpResponse("Unauthorized", status=403)

    # Get the logged-in organization's details
    organization = request.user.customorganization  # Ensure this is the correct organization model field

    # Count unread messages for the organization
    unread_messages = Message.objects.filter(organization=organization, is_read=False).count()

    return render(request, 'organization_dashboard.html', {
        'organization': organization,
        'unread_messages': unread_messages
    })


# View to display inbox and mark messages as read
def inbox(request, organization_id):
    """
    Displays messages for the organization and marks them as read if they are unread.
    """
    # Fetch the organization by ID
    print(f"Fetching messages for organization ID: {organization_id}")  # Debugging line
    organization = get_object_or_404(CustomOrganization, id=organization_id)

    # Get messages related to the organization
    messages = Message.objects.filter(organization=organization).order_by('-created_at')

    # Mark unread messages as read
    unread_messages = messages.filter(is_read=False)  # Only unread messages
    if unread_messages.exists():
        unread_messages.update(is_read=True)  # Update all unread messages in one query
        print(f"Marked {unread_messages.count()} messages as read.")  # Debugging line

    # Return the inbox page with all messages (now marked as read)
    return render(request, 'organization/inbox.html', {'messages': messages})

#edit_profile
from django.shortcuts import render, redirect
from main_app.models import CustomOrganization
from django.contrib.auth.hashers import make_password
from django.http import Http404

def edit_profile(request):
    # Fetch organization_id from the session
    organization_id = request.session.get('organization_id')

    # Check if organization_id exists in session
    if not organization_id:
        return redirect('main_app:login')  # Redirect to the login page if no organization_id in session
    
    try:
        # Fetch the organization using the id from the session
        organization = CustomOrganization.objects.get(id=organization_id)
    except CustomOrganization.DoesNotExist:
        raise Http404("Organization not found")  # Handle case where the organization does not exist

    # Handle the POST request to update the organization's details
    if request.method == "POST":
        # Fetch the form data from the POST request
        company_name = request.POST.get('company_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        is_active = request.POST.get('is_active') == 'on'

        # Update the organization profile with the new data
        organization.company_name = company_name
        organization.email = email

        # If a new password is entered, hash it and update
        if password:
            hashed_password = make_password(password)  # Hash the password before saving
            organization.password = hashed_password

        organization.is_active = is_active
        organization.save()

        # Redirect to the profile page after saving the changes
        return redirect('profile')  # Adjust 'profile' to the actual name of your profile URL in urls.py

    # Render the edit profile page with the current organization data
    return render(request, 'organization/edit_profile.html', {'organization': organization})

from django.shortcuts import render, get_object_or_404
from django.contrib import messages
from organization.models import Message, CustomOrganization
from student.models import Application

def manage_applications(request):
    # Ensure the user is logged in and has an organization ID in the session
    if 'organization_id' not in request.session:
        messages.error(request, "You must be logged in to access this page.")
        return redirect('main_app:login')  # Redirect to login if no organization ID in session

    # Get the organization tied to the logged-in user via session
    organization_id = request.session['organization_id']
    organization = get_object_or_404(CustomOrganization, id=organization_id)

    # Fetch unread notifications specific to the organization
    notifications = Message.objects.filter(organization=organization, is_read=False)

    # Fetch pending applications for internships tied to this organization
    applications = Application.objects.filter(internship__organization=organization, status='pending')

    # Optionally mark notifications as read
    notifications.update(is_read=True)

    # Render the manage_applications template with the required data
    return render(request, 'organization/manage_applications.html', {
        'notifications': notifications,
        'applications': applications,
    })

from django.shortcuts import get_object_or_404, redirect, render
from student.models import Application, StudentMessage
from organization.models import CustomOrganization
from django.contrib import messages

def review_application(request, application_id):
    # Ensure the user is logged in and has an organization ID in the session
    if 'organization_id' not in request.session:
        messages.error(request, "You must be logged in to access this page.")
        return redirect('main_app:login')  # Redirect to login if no organization ID in session

    # Get the organization tied to the logged-in user via session
    organization_id = request.session['organization_id']
    organization = get_object_or_404(CustomOrganization, id=organization_id)

    # Get the application to review
    application = get_object_or_404(Application, id=application_id)

    # Check if the logged-in organization is associated with the internship
    if application.internship.organization != organization:
        messages.error(request, "You are not authorized to review this application.")
        return redirect('manage_applications')

    # Handle application approval/rejection
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'approve':
            application.status = 'selected'
            # Send a message to the student about approval
            StudentMessage.objects.create(
                student=application.student,  # The student applying for the internship
                organization=organization,    # The organization that is approving the application
                subject="Application Approved",
                body=f"Dear {application.student.username}, your application for the internship '{application.internship.title}' has been approved.",
            )
            application.save()
            messages.success(request, "Application approved and notification sent to the student.")
        elif action == 'reject':
            application.status = 'rejected'
            # Send a message to the student about rejection
            StudentMessage.objects.create(
                student=application.student,
                organization=organization,
                subject="Application Rejected",
                body=f"Dear {application.student.username}, we regret to inform you that your application for the internship '{application.internship.title}' has been rejected.",
            )
            application.save()
            messages.success(request, "Application rejected and notification sent to the student.")

        return redirect('manage_applications')

    return render(request, 'organization/review_application.html', {'application': application})


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .forms import WorkshopForm
from main_app.models import CustomOrganization
from .models import Workshop

def create_workshop(request):
    if request.method == 'POST':
        form = WorkshopForm(request.POST, request.FILES)
        
        if form.is_valid():
            # Get the organization ID from session
            organization_id = request.session.get('organization_id')
            if not organization_id:
                messages.error(request, "Organization not found.")
                return redirect('main_app:login')  # Redirect if no organization is found

            organization = get_object_or_404(CustomOrganization, id=organization_id)

            # Check for soft-deleted workshop with the same title
            existing_workshop = Workshop.objects.filter(
                organization=organization,
                title=form.cleaned_data['title'],
                is_deleted=True
            ).first()

            if existing_workshop:
                if 'confirm_restore' not in request.POST:
                    # Ask for confirmation before restoring
                    return render(request, 'organization/confirm_restore.html', {
                        'existing_workshop': existing_workshop,
                        'form': form
                    })

                # Restore the deleted workshop
                existing_workshop.is_deleted = False
                existing_workshop.status = 'pending'  # Reset status for review
                existing_workshop.save()
                messages.success(request, f"Workshop '{existing_workshop.title}' has been restored successfully.")
            else:
                # Create a new workshop
                workshop = form.save(commit=False)
                workshop.organization = organization  # Assign organization
                workshop.save()
                messages.success(request, 'Workshop created successfully!')

            return redirect('main_app:organization_dashboard')  # Adjust this to your actual dashboard URL

    else:
        form = WorkshopForm()

    return render(request, 'organization/create_workshop.html', {'form': form})

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Workshop, CustomOrganization
from .forms import WorkshopForm

# View for displaying all workshops of the logged-in organization
def view_workshops(request):
    organization_id = request.session.get('organization_id')
    if not organization_id:
        return redirect('main_app:login')
    
    organization = get_object_or_404(CustomOrganization, id=organization_id)
    
    # Fetch workshops posted by the organization
    workshops = Workshop.objects.filter(
        organization=organization,
        is_deleted=False,
        status__in=['approved', 'pending']
    ).order_by('updated_at')
    
    return render(request, 'organization/view_workshops.html', {'workshops': workshops})

# View for editing a workshop
from django.shortcuts import render, redirect, get_object_or_404
from .forms import WorkshopForm
from .models import Workshop
from django.contrib import messages

def edit_workshop(request, workshop_id):
    workshop = get_object_or_404(Workshop, id=workshop_id)

    # Check the value of the date field
    print(f"Workshop Date: {workshop.date}")

    if request.method == "POST":
        form = WorkshopForm(request.POST, request.FILES, instance=workshop)
        if form.is_valid():
            workshop.status = 'pending'
            form.save()  # Save the form to update the workshop
            messages.success(request, "Workshop updated successfully!")
            return redirect('view_workshops')  # Redirect to the workshops page after successful save
        else:
            messages.error(request, "There was an error updating the workshop.")
            print(form.errors)  # For debugging purposes
    else:
        form = WorkshopForm(instance=workshop)  # Get the form with the current workshop data
    
    return render(request, 'organization/edit_workshop.html', {'form': form, 'workshop': workshop})

# View for deleting a workshop (soft delete)
def delete_workshop(request, id):
    workshop = get_object_or_404(Workshop, id=id, organization=request.user.customorganization)

    if workshop.is_deleted:
        messages.warning(request, "This workshop has already been deleted.")
        return redirect('view_workshops')

    workshop.is_deleted = True
    workshop.status = 'pending'
    workshop.save()

    messages.success(request, "Workshop deleted successfully.")
    return redirect('view_workshops')

# View to show all deleted workshops
def view_deleted_workshops(request):
    organization_id = request.session.get('organization_id')

    if not organization_id:
        messages.warning(request, "Please log in to continue.")
        return redirect('main_app:login')

    organization = get_object_or_404(CustomOrganization, id=organization_id)

    deleted_workshops = Workshop.objects.filter(
        organization=organization,
        is_deleted=True
    ).order_by('-updated_at')

    return render(request, 'organization/view_deleted_workshops.html', {
        'deleted_workshops': deleted_workshops
    })

# View to confirm workshop deletion (Soft Delete)
def confirm_delete_workshop(request, workshop_id):
    # Get the organization ID from the session
    organization_id = request.session.get('organization_id')
    
    if not organization_id:
        return redirect('main_app:login')  # Redirect if not logged in

    # Ensure the workshop belongs to the logged-in organization and is not already deleted
    workshop = get_object_or_404(Workshop, id=workshop_id, is_deleted=False, organization_id=organization_id)

    if request.method == 'POST':
        # Soft delete the workshop
        workshop.is_deleted = True
        workshop.status = 'pending'  # Set status to pending (optional)
        workshop.save()

        messages.success(request, "Workshop deleted successfully.")
        return redirect('view_workshops')  # Redirect to the workshops list
    return render(request, 'organization/confirm_delete_workshop.html', {'workshop': workshop})

# View to recover a deleted workshop
def recover_workshop(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)

    if workshop.is_deleted:
        workshop.is_deleted = False
        workshop.status = 'pending'
        workshop.save()

        messages.success(request, "Workshop recovered successfully.")

    return redirect('view_deleted_workshops')

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Workshop, CustomOrganization

# View to show rejected workshops
def view_rejected_workshop(request):
    organization_id = request.session.get('organization_id')

    # Redirect to login if no organization is found in the session
    if not organization_id:
        messages.warning(request, "Please log in to continue.")
        return redirect('main_app:login')

    # Fetch the organization
    organization = get_object_or_404(CustomOrganization, id=organization_id)

    # Fetch only rejected workshops for the organization
    rejected_workshops = Workshop.objects.filter(
        organization=organization,
        is_deleted=False,
        status='rejected'
    ).order_by('-updated_at')  # Show the latest rejected workshops first

    return render(request, 'organization/view_rejected_workshop.html', {
        'rejected_workshops': rejected_workshops
    })

from django.shortcuts import render, get_object_or_404, redirect
from organization.models import Internship, CustomOrganization
from student.models import Application

def approved_internship_applicants(request):
    organization_id = request.session.get('organization_id')
    if not organization_id:
        return redirect('main_app:login')

    organization = get_object_or_404(CustomOrganization, id=organization_id)

    # Get internships for this org that have selected applicants
    internships = Internship.objects.filter(
        organization=organization,
        application__status="selected"
    ).distinct()

    internship_data = {}
    for internship in internships:
        selected_applicants = Application.objects.filter(
            internship=internship,
            status="selected",
            version=internship.version
        )
        internship_data[internship] = selected_applicants

    return render(request, 'organization/approved_internships.html', {
        'internship_data': internship_data
    })

from django.shortcuts import render, get_object_or_404, redirect
from organization.models import Workshop, CustomOrganization
from student.models import WorkshopApplicant

def approved_workshop_applicants(request):
    organization_id = request.session.get('organization_id')
    if not organization_id:
        return redirect('main_app:login')

    organization = get_object_or_404(CustomOrganization, id=organization_id)

    # Get workshops for this org that have active applicants
    workshops = Workshop.objects.filter(
        organization=organization,
        workshopapplicant__status="applied"
    ).distinct()

    workshop_data = {}
    for workshop in workshops:
        active_participants = WorkshopApplicant.objects.filter(
            workshop=workshop,
            status="applied"
        )
        workshop_data[workshop] = active_participants

    return render(request, 'organization/approved_workshops.html', {
        'workshop_data': workshop_data
    })

from django.shortcuts import render, redirect, get_object_or_404
from django.http import Http404
from main_app.models import CustomOrganization
from student.models import Questionnaire, Resource

def manage_tipstricks(request):
    # Get organization ID from session
    organization_id = request.session.get('organization_id')

    if not organization_id:
        return redirect('main_app:login')  # Redirect to login if no session

    organization = get_object_or_404(CustomOrganization, id=organization_id)

    # Fetch only the organization's added content
    questionnaires = Questionnaire.objects.filter(organization=organization, is_deleted=False)
    resources = Resource.objects.filter(organization=organization, is_deleted=False)

    context = {
        'organization': organization,
        'questionnaires': questionnaires,
        'resources': resources
    }
    return render(request, 'organization/manage_tipstricks.html', context)

# -------------------- ADD QUESTIONNAIRE --------------------
def add_questionnaire(request):
    organization_id = request.session.get('organization_id')
    if not organization_id:
        return redirect('main_app:login')

    organization = get_object_or_404(CustomOrganization, id=organization_id)

    if request.method == "POST":
        role = request.POST.get('role')
        question = request.POST.get('question')
        answer = request.POST.get('answer')

        Questionnaire.objects.create(
            organization=organization,
            role=role,
            question=question,
            answer=answer,
            is_approved=False  # Needs admin approval
        )

        return redirect('manage_tipstricks')

    return render(request, 'organization/add_questionnaire.html', {'organization': organization})

# -------------------- ADD ARTICLE/VIDEO --------------------
def add_resource(request):
    organization_id = request.session.get('organization_id')
    if not organization_id:
        return redirect('main_app:login')

    organization = get_object_or_404(CustomOrganization, id=organization_id)

    if request.method == "POST":
        title = request.POST.get('title')
        url = request.POST.get('url')
        category = request.POST.get('category')  # Video or Article

        Resource.objects.create(
            organization=organization,
            title=title,
            url=url,
            category=category,
            is_approved=False  # Needs admin approval
        )

        return redirect('manage_tipstricks')

    return render(request, 'organization/add_resource.html', {'organization': organization})

# -------------------- DELETE (Soft Delete) --------------------
def delete_questionnaire(request, q_id):
    organization_id = request.session.get('organization_id')
    if not organization_id:
        return redirect('main_app:login')

    questionnaire = get_object_or_404(Questionnaire, id=q_id, organization_id=organization_id)
    questionnaire.is_deleted = True
    questionnaire.save()

    return redirect('manage_tipstricks')

def delete_resource(request, r_id):
    organization_id = request.session.get('organization_id')
    if not organization_id:
        return redirect('main_app:login')

    resource = get_object_or_404(Resource, id=r_id, organization_id=organization_id)
    resource.is_deleted = True
    resource.save()

    return redirect('manage_tipstricks')
