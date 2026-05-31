from django.db import models
from django.core.exceptions import ValidationError
from main_app.models import CustomOrganization ,CustomStudent # Import CustomOrganization from main_app

class Internship(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField()
    start_date = models.DateField()
    duration = models.PositiveIntegerField()  # Duration in months
    location = models.CharField(max_length=100)
    stipend = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    skills = models.TextField()
    deadline = models.DateField()
    image = models.ImageField(upload_to='internship_flyers/', null=True, blank=True)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    organization = models.ForeignKey(CustomOrganization, on_delete=models.CASCADE)
    keywords = models.CharField(max_length=255, default='N/A')
    is_free = models.BooleanField(default=True)
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Specify the amount if the internship is not free."
    )  
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    version = models.PositiveIntegerField(default=1)  # NEW FIELD to track internship updates

    def clean(self):
        """ Ensure correct payment rules """
        if not self.is_free and (self.amount is None or self.amount <= 0):
            raise ValidationError("Amount must be provided and greater than 0 if the internship is not free.")

    def save(self, *args, **kwargs):
        """
        Auto-increment version when updating any field.
        """
        if self.pk:  # If internship exists (edit mode)
            original = Internship.objects.get(pk=self.pk)

            # Compare all fields except version
            fields_to_check = [field.name for field in self._meta.fields if field.name != "version"]
            for field in fields_to_check:
                if getattr(original, field) != getattr(self, field):  # Field changed
                    self.version += 1
                    break  # No need to check further, increment only once

        super().save(*args, **kwargs)  # Save the updated instance

    def __str__(self):
        return f"{self.title} (Version {self.version})"

    
class Message(models.Model):
    organization = models.ForeignKey(CustomOrganization, on_delete=models.CASCADE)
    subject = models.CharField(max_length=255)
    body = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message to {self.organization.company_name} - {self.subject}"
    
from django.db import models
from django.contrib.auth.models import User

class Workshop(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    organization = models.ForeignKey(CustomOrganization, on_delete=models.CASCADE, related_name="workshops")
    title = models.CharField(max_length=255)
    description = models.TextField()
    date = models.DateField()
    duration = models.CharField(max_length=50)
    location = models.CharField(max_length=255)
    fees = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    capacity = models.PositiveIntegerField(default=50)
    participants = models.ManyToManyField(CustomStudent, related_name="workshops", blank=True)
    
    # New Fields
    is_deleted = models.BooleanField(default=False)  # Soft delete flag
    created_at = models.DateTimeField(auto_now_add=True)  # Timestamp when created
    updated_at = models.DateTimeField(auto_now=True)  # Timestamp when updated
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')  # Status (Pending, Approved, Rejected)
    keywords = models.CharField(max_length=255, blank=True, null=True)  # Keywords for search

    def is_full(self):
        return self.participants.count() >= self.capacity

    def __str__(self):
        return self.title

