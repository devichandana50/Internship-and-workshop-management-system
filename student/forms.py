from django import forms
from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError
from main_app.models import CustomStudent

class CustomStudentForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        required=False,
        label='Password (leave blank to keep unchanged)'
    )

    class Meta:
        model = CustomStudent
        fields = ['email', 'username', 'password']
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        
        # Check if email already exists in the database
        if CustomStudent.objects.filter(email=email).exclude(id=self.instance.id).exists():
            raise ValidationError("This email is already registered.")
        
        return email

    def save(self, commit=True):
        student = super().save(commit=False)
        if self.cleaned_data['password']:  # Check if a new password is provided
            student.password = make_password(self.cleaned_data['password'])  # Hash the password
        if commit:
            student.save()
        return student

from django import forms
from .models import Application

class ApplicationForm(forms.ModelForm):
    # Auto-filled fields (readonly)
    name = forms.CharField(widget=forms.TextInput(attrs={'readonly': 'readonly'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'readonly': 'readonly'}))

    class Meta:
        model = Application
        fields = [
            'name', 'email', 'contact_number', 'education_status',
            'cgpa', 'resume', 'cover_page', 'linkedin_profile'
        ]
        widgets = {
            'cover_page': forms.Textarea(attrs={'rows': 4}),
            'linkedin_profile': forms.URLInput(attrs={'placeholder': 'https://linkedin.com/in/username'}),
        }

    def __init__(self, *args, **kwargs):
        """ 
        Capture the student and internship objects for validation
        """
        self.student = kwargs.pop('student', None)
        self.internship = kwargs.pop('internship', None)
        super().__init__(*args, **kwargs)

    def clean(self):
        """
        Prevent duplicate applications for the same internship version.
        """
        cleaned_data = super().clean()

        # Ensure student and internship are available
        if not self.student or not self.internship:
            return cleaned_data

        # Get the internship version
        version = self.internship.version  

        # Check if the student has already applied for this internship version
        existing_application = Application.objects.filter(
            student=self.student,
            internship=self.internship,
            version=version  # Match by version
        ).exists()  # Use `.exists()` instead of `.first()`

        if existing_application:
            raise forms.ValidationError("You have already applied for this internship version.")

        return cleaned_data

from django import forms
from .models import Questionnaire, Resource

class QuestionnaireForm(forms.ModelForm):
    class Meta:
        model = Questionnaire
        fields = ['role', 'question', 'answer']

class ResourceForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = ['title', 'url', 'category']
