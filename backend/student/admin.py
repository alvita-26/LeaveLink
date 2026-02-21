from django.contrib import admin
from django.utils import timezone
from .models import CustomUser, StudentProfile, LeaveRequest


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'role', 'is_active')
    list_filter = ('role', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    fieldsets = (
        ('Personal Info', {
            'fields': ('username', 'email', 'first_name', 'last_name', 'password')
        }),
        ('Role & Status', {
            'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'is_email_verified')
        }),
        ('Permissions', {
            'fields': ('groups', 'user_permissions')
        }),
        ('Important Dates', {
            'fields': ('last_login', 'date_joined')
        }),
    )


@admin.register(StudentProfile)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('register_number', 'user', 'department', 'semester', 'parent_name')
    list_filter = ('department', 'semester', 'created_at')
    search_fields = ('register_number', 'user__email', 'user__first_name', 'user__last_name')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Student Info', {
            'fields': ('user', 'register_number')
        }),
        ('Contact Details', {
            'fields': ('phone_number',)
        }),
        ('Academic Info', {
            'fields': ('department', 'semester')
        }),
        ('Parent/Guardian Info', {
            'fields': ('parent_name', 'parent_email', 'parent_phone')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'get_student_name',
        'leave_type',
        'from_date',
        'to_date',
        'status',
        'created_at'
    )
    list_filter = (
        'leave_type',
        'status',
        'created_at',
        'student__department'
    )
    search_fields = (
        'student__register_number',
        'student__user__email',
        'student__user__first_name',
        'reason'
    )
    readonly_fields = (
        'approved_at',
        'created_at',
        'updated_at',
    )
    fieldsets = (
        ('Leave Details', {
            'fields': ('student', 'leave_type', 'from_date', 'to_date', 'reason')
        }),
        ('Admin Decision', {
            'fields': (
                'status',
                'remarks',
                'approved_by',
                'approved_at'
            )
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def get_student_name(self, obj):
        return f"{obj.student.user.get_full_name()} ({obj.student.register_number})"
    get_student_name.short_description = 'Student'
    
    actions = ['approve_leaves', 'reject_leaves']
    
    def approve_leaves(self, request, queryset):
        for leave in queryset:
            leave.status = 'approved'
            leave.approved_by = request.user
            leave.approved_at = timezone.now()
            leave.save()
        self.message_user(request, "Selected leaves have been approved.")
    approve_leaves.short_description = "Approve selected leaves"
    
    def reject_leaves(self, request, queryset):
        for leave in queryset:
            leave.status = 'rejected'
            leave.approved_by = request.user
            leave.approved_at = timezone.now()
            leave.save()
        self.message_user(request, "Selected leaves have been rejected.")
    reject_leaves.short_description = "Reject selected leaves"
