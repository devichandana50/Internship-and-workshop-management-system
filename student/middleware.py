from django.shortcuts import redirect
from django.contrib import messages
from main_app.models import CustomStudent,CustomOrganization

class AccountStatusMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user_id = request.session.get('user_id')  # Student
        org_id = request.session.get('organization_id')  # Organization

        # Check if student is blocked
        if user_id:
            try:
                student = CustomStudent.objects.get(id=user_id)
                if student.is_blocked:
                    del request.session['user_id']
                    messages.error(request, "Your account has been blocked.")
                    return redirect('main_app:login')
            except CustomStudent.DoesNotExist:
                pass

        # Check if organization is inactive
        if org_id:
            try:
                organization = CustomOrganization.objects.get(id=org_id)
                if not organization.is_active:
                    del request.session['organization_id']
                    messages.error(request, "Your organization account is inactive.")
                    return redirect('main_app:login')
            except CustomOrganization.DoesNotExist:
                pass

        return self.get_response(request)
