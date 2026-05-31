from django.db import models
from main_app.models import CustomStudent
from organization.models import Internship, Workshop

class Application(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('shortlisted', 'Shortlisted'),
        ('rejected', 'Rejected'),
        ('selected', 'Selected'),
    ]

    student = models.ForeignKey(CustomStudent, on_delete=models.CASCADE)
    internship = models.ForeignKey(Internship, on_delete=models.CASCADE, null=True, blank=True)  # Allow workshop usage
    workshop = models.ForeignKey(Workshop, on_delete=models.CASCADE, null=True, blank=True)  # Added for workshops
    name = models.CharField(max_length=255)  # Auto-filled from student data
    email = models.EmailField()  # Auto-filled from student data
    contact_number = models.CharField(max_length=15)
    education_status = models.CharField(max_length=100)  # Manually entered qualification
    cgpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)  # Added CGPA field
    resume = models.FileField(upload_to='resumes/')
    cover_page = models.TextField()
    linkedin_profile = models.URLField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')  # Status of the application
    applied_at = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False, help_text="Indicates whether the application has been paid for.")
    version = models.PositiveIntegerField(default=1)  # NEW: Track internship updates
    created_at = models.DateTimeField(auto_now_add=True)


    class Meta:
        unique_together = ('student', 'internship', 'version')  # Prevent duplicate applications for the same version

    def __str__(self):
        return f"{self.student} - {self.internship or self.workshop} ({self.status})"


from django.db import models
from main_app.models import CustomStudent
from organization.models import CustomOrganization  # Assuming the sender is an organization

class StudentMessage(models.Model):
    student = models.ForeignKey(CustomStudent, on_delete=models.CASCADE)
    organization = models.ForeignKey(CustomOrganization, on_delete=models.CASCADE)
    subject = models.CharField(max_length=255)
    body = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.organization.company_name} to {self.student.username} - {self.subject}"

# student/models.py

from django.db import models
from main_app.models import CustomStudent
from organization.models import Workshop

class WorkshopApplicant(models.Model):
    STATUS_CHOICES = [
        ('applied', 'Applied'),
        ('canceled', 'Canceled'),
    ]

    student = models.ForeignKey(CustomStudent, on_delete=models.CASCADE)
    workshop = models.ForeignKey(Workshop, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    email = models.EmailField()
    applied_at = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='applied')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)  # New field to track status changes

    def __str__(self):
        return f"{self.name} - {self.workshop.title} ({self.status})"
    
    def is_canceled(self):
        return self.status == 'canceled'

    def is_active(self):
        return self.status == 'applied'

from django.db import models
from main_app.models import CustomOrganization, CustomStudent
from django.core.exceptions import ValidationError

class Experience(models.Model):
    student = models.ForeignKey(CustomStudent, on_delete=models.CASCADE)
    role = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField()
    date_posted = models.DateTimeField(auto_now_add=True)
    upvotes = models.PositiveIntegerField(default=0)
    is_approved = models.BooleanField(default=False)  # Admin approval
    is_deleted=models.BooleanField(default=False)

class Questionnaire(models.Model):
    student = models.ForeignKey(CustomStudent, on_delete=models.CASCADE, null=True, blank=True)
    organization = models.ForeignKey(CustomOrganization, on_delete=models.CASCADE, null=True, blank=True)
    role = models.CharField(max_length=255)
    question = models.TextField()
    answer = models.TextField(blank=True, null=True)
    date_posted = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=False)
    is_deleted=models.BooleanField(default=False)


class Resource(models.Model):
    student = models.ForeignKey(CustomStudent, on_delete=models.CASCADE, null=True, blank=True)
    organization = models.ForeignKey(CustomOrganization, on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=255)
    url = models.URLField()
    category = models.CharField(max_length=50, choices=[("Video", "Video"), ("Article", "Article")])
    date_posted = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=False)
    is_deleted=models.BooleanField(default=False)


    def save(self, *args, **kwargs):
        if not self.student and not self.organization:
            raise ValidationError("Either student or organization must be provided.")
        super().save(*args, **kwargs)
