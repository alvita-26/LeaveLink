from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.crypto import get_random_string
from datetime import timedelta


class CustomUser(AbstractUser):
    """Custom User model for Student Leave Management"""
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('admin', 'Admin'),
    ]
    
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='student'
    )
    is_email_verified = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.role})"


class StudentProfile(models.Model):
    """Student profile model"""
    DEPARTMENT_CHOICES = [
        ('bca', 'BCA'),
        ('bba', 'BBA'),
        ('bcom', 'BCOM'),
        ('bsw', 'BSW'),
        ('bsc_maths', 'Bsc Maths'),
        ('bsc_physics', 'Bsc Physics'),
        ('bsc_economics', 'Bsc Economics'),
    ]
    
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='student_profile'
    )
    register_number = models.CharField(
        max_length=20,
        unique=True
    )
    phone_number = models.CharField(
        max_length=15
    )
    department = models.CharField(
        max_length=20,
        choices=DEPARTMENT_CHOICES
    )
    semester = models.IntegerField(
        choices=[(i, f'Semester {i}') for i in range(1, 9)]
    )
    parent_name = models.CharField(
        max_length=100
    )
    parent_email = models.EmailField()
    parent_phone = models.CharField(
        max_length=15,
        blank=True
    )
    attendance_percentage = models.FloatField(default=100.0)
    must_change_password = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['register_number']
    
    def __str__(self):
        return f"{self.user.get_full_name()} ({self.register_number})"


class LeaveRequest(models.Model):
    """Leave request model"""
    LEAVE_TYPE_CHOICES = [
        ('medical', 'Medical Leave'),
        ('personal', 'Personal Leave'),
        ('on_duty', 'On Duty Leave'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='leave_requests'
    )
    leave_type = models.CharField(
        max_length=20,
        choices=LEAVE_TYPE_CHOICES
    )
    from_date = models.DateField()
    to_date = models.DateField()
    reason = models.TextField()
    document = models.FileField(
        upload_to='leave_documents/',
        null=True,
        blank=True
    )
    
    # Admin approval
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    remarks = models.TextField(
        blank=True
    )
    approved_at = models.DateTimeField(
        null=True,
        blank=True
    )
    approved_by = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_leaves'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.register_number} - {self.from_date} to {self.to_date}"
    
    @property
    def number_of_days(self):
        """Calculate number of leave days"""
        return (self.to_date - self.from_date).days + 1

class Attendance(models.Model):
    """Model to track daily attendance"""
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
    ]
    
    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )
    date = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='present'
    )
    remarks = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date']
        unique_together = ['student', 'date']
        verbose_name_plural = 'Attendance'
    
    def __str__(self):
        return f"{self.student.register_number} - {self.date} - {self.status}"
