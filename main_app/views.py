from django.shortcuts import render, redirect
from django.contrib import messages
from .models import CustomStudent, CustomOrganization
from .forms import StudentSignupForm, OrganizationSignupForm

# Home view
def home(request):
    return render(request, 'home.html')

# Choose role view
def choose_role(request):
    return render(request, 'choose_role.html')

from django.contrib.auth.hashers import make_password

def student_signup(request):
    if request.method == 'POST':
        form = StudentSignupForm(request.POST)
        if form.is_valid():
            # Save hashed password to CustomStudent table
            CustomStudent.objects.create(
                email=form.cleaned_data['email'],
                username=form.cleaned_data['username'],
                password=make_password(form.cleaned_data['password']),  # Hash the password
            )
            messages.success(request, "Student signup successful!")
            return redirect('main_app:login')  # Redirect to login page
    else:
        form = StudentSignupForm()
    return render(request, 'student_signup.html', {'form': form})

def organization_signup(request):
    if request.method == 'POST':
        form = OrganizationSignupForm(request.POST)
        if form.is_valid():
            # Save hashed password to CustomOrganization table
            CustomOrganization.objects.create(
                company_name=form.cleaned_data['company_name'],
                email=form.cleaned_data['email'],
                password=make_password(form.cleaned_data['password']),  # Hash the password
            )
            messages.success(request, "Organization signup successful!")
            return redirect('main_app:login')  # Redirect to login page
    else:
        form = OrganizationSignupForm()
    return render(request, 'organization_signup.html', {'form': form})

# main_app/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import CustomStudent, CustomOrganization, AdminModel
from django.contrib.auth.hashers import check_password

def user_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        # Check if the email exists in the CustomStudent table
        try:
            student = CustomStudent.objects.get(email=email)
            if student.is_blocked:
                messages.error(request, "Your account has been blocked. Please contact support.")
                return redirect('main_app:login')

            # Verify hashed password
            if check_password(password, student.password):
                request.session['user_id'] = student.id
                messages.success(request, "Login successful!")
                return redirect('student_home')  # Redirect to student home page
            else:
                messages.error(request, "Invalid email or password.")
        except CustomStudent.DoesNotExist:
            pass

        # Check CustomOrganization table
        try:
            organization = CustomOrganization.objects.get(email=email)
            if not organization.is_active:
                messages.error(request, "Your organization account is inactive. Please contact support.")
                return redirect('main_app:login')

            if check_password(password, organization.password):  # Verify hashed password
                request.session['organization_id'] = organization.id
                messages.success(request, "Login successful!")
                return redirect('main_app:organization_dashboard')  # Redirect to organization dashboard
            else:
                messages.error(request, "Invalid email or password.")
        except CustomOrganization.DoesNotExist:
            pass

        try:
                admin = AdminModel.objects.get(email=email)
                if admin and admin.password == password: # Verify hashed password
                    messages.success(request, "Login successful!")
                    return redirect('main_app:admin_dashboard') 
                else:
                    messages.error(request, "Invalid admin credentials.") # Redirect to organization dashboard
        except AdminModel.DoesNotExist:
            pass
        messages.error(request, "Invalid email or password")
    return render(request, 'login.html')

# Student homepage
def home(request):
    return render(request, 'home.html')

# Organization dashboard
def organization_dashboard(request):
    organization_id = request.session.get('organization_id')
    if organization_id:
        organization = CustomOrganization.objects.get(id=organization_id)
        return render(request, 'organization_dashboard.html', {'organization': organization})
    else:
        return redirect('main_app:login')

# Admin dashboard
def admin_dashboard(request):
    return render(request, 'admin_dashboard.html')

from django.contrib.auth import logout
from django.shortcuts import redirect
# Admin Logout
def admin_logout(request):
    """Logout the admin and redirect to the login page."""
    logout(request)
    return redirect('main_app:login')
# Organization Logout
def organization_logout(request):
    """Logout the organization and redirect to the login page."""
    logout(request)
    return redirect('main_app:login') 
#student logout
def student_logout(request):
    """Logout the student and redirect to the home page."""
    logout(request)
    return redirect('main_app:home')

from django.shortcuts import render, get_object_or_404
from organization.models import Message
from django.http import HttpResponse
from main_app.models import CustomOrganization

def organization_dashboard(request):
    """
    Dashboard for the organization. Displays a count of unread messages.
    """
    # Fetch the organization ID from the session
    organization_id = request.session.get('organization_id')
    if not organization_id:
        return HttpResponse("Unauthorized", status=403)
    
    # Fetch the organization object
    organization = get_object_or_404(CustomOrganization, id=organization_id)

    # Count unread messages for the organization
    unread_messages = Message.objects.filter(organization=organization, is_read=False).count()

    # Pass unread messages to the template
    return render(request, 'organization_dashboard.html', {
        'organization': organization,
        'unread_messages': unread_messages
    })
