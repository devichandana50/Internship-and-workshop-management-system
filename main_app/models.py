from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin

# Custom Student Model
class CustomStudent(models.Model):
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=150, unique=True)
    password = models.CharField(max_length=128)  # Store hashed password
    is_blocked = models.BooleanField(default=False)  # Field to track blocked status
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.username

class CustomOrganization(models.Model):
    company_name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)
    is_active = models.BooleanField(default=True)  # New field
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.company_name

#admin model
class AdminModel(models.Model):
    username = models.CharField(max_length=150, unique=True, default="admin")
    email = models.EmailField(unique=True, default="admin@gmail.com")
    password = models.CharField(max_length=128, default="adminpassword")

    def __str__(self):
        return self.username
