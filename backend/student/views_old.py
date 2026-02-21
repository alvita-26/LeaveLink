from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework import serializers
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from .models import CustomUser, Student, LeaveRequest
from .serializers import (
    CustomUserSerializer,
    StudentRegistrationSerializer,
    StudentListSerializer,
    StudentDetailSerializer,
    LeaveRequestSerializer,
    ParentApprovalSerializer,
    AdminApprovalSerializer,
)


class IsStudent(permissions.BasePermission):
    """Check if user is a student"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'student'


class IsAdmin(permissions.BasePermission):
    """Check if user is an admin"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'admin'


class RegisterViewSet(viewsets.ModelViewSet):
    """Handle user registration (Student & Admin)"""
    queryset = Student.objects.all()
    serializer_class = StudentRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        data = request.data
        
        # Validate required fields for student registration
        required_fields = [
            'first_name', 'last_name', 'email', 'password',
            'register_number', 'phone_number', 'department',
            'semester', 'parent_name', 'parent_email'
        ]
        
        for field in required_fields:
            if field not in data:
                return Response(
                    {field: f"This field is required."},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Check if user already exists
        if CustomUser.objects.filter(email=data['email']).exists():
            return Response(
                {"email": "User with this email already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if register number already exists
        if Student.objects.filter(register_number=data['register_number']).exists():
            return Response(
                {"register_number": "Student with this register number already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create user
        user = CustomUser.objects.create_user(
            username=data['email'],
            email=data['email'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            password=data['password'],
            role='student',
        )
        
        # Create student profile
        student = Student.objects.create(
            user=user,
            register_number=data['register_number'],
            phone_number=data['phone_number'],
            department=data['department'],
            semester=data['semester'],
            parent_name=data['parent_name'],
            parent_email=data['parent_email'],
            parent_phone=data.get('parent_phone', ''),
        )
        
        serializer = self.get_serializer(student)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class LoginViewSet(viewsets.ViewSet):
    """Handle user login"""
    permission_classes = [permissions.AllowAny]
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        
        if not email or not password:
            return Response(
                {"error": "Email and password required."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            return Response(
                {"error": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        if not user.check_password(password):
            return Response(
                {"error": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Generate or get token
        token, _ = Token.objects.get_or_create(user=user)
        
        response_data = {
            'token': token.key,
            'user': CustomUserSerializer(user).data,
        }
        
        if user.role == 'student':
            student = Student.objects.get(user=user)
            response_data['student'] = StudentDetailSerializer(student).data
        
        return Response(response_data)


class StudentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing student profiles"""
    queryset = Student.objects.all()
    permission_classes = [IsAdmin]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return StudentListSerializer
        return StudentDetailSerializer
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        """Get current student profile"""
        try:
            student = Student.objects.get(user=request.user)
            serializer = StudentDetailSerializer(student)
            return Response(serializer.data)
        except Student.DoesNotExist:
            return Response(
                {"error": "Student profile not found."},
                status=status.HTTP_404_NOT_FOUND
            )


class LeaveRequestViewSet(viewsets.ModelViewSet):
    """ViewSet for managing leave requests"""
    serializer_class = LeaveRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Return leaves based on user role"""
        user = self.request.user
        
        if user.role == 'admin':
            return LeaveRequest.objects.all().select_related('student__user', 'approved_by')
        elif user.role == 'student':
            try:
                student = Student.objects.get(user=user)
                return LeaveRequest.objects.filter(student=student)
            except Student.DoesNotExist:
                return LeaveRequest.objects.none()
        
        return LeaveRequest.objects.none()
    
    def perform_create(self, serializer):
        """Create a leave request for the current student"""
        try:
            student = Student.objects.get(user=self.request.user)
            leave_request = serializer.save(student=student)
            # Leave created with pending admin status
        except Student.DoesNotExist:
            raise serializers.ValidationError("Student profile not found.")
    
    def send_parent_approval_email(self, leave_request):
        """Send approval email to parent with approval links"""
        approval_url = f"{settings.FRONTEND_URL}/parent-approval/{leave_request.parent_approval_token}"
        reject_url = f"{settings.FRONTEND_URL}/parent-approval/{leave_request.parent_approval_token}?action=reject"
        
        subject = f"Leave Request Approval Required - {leave_request.student.register_number}"
        
        # Create email context
        context = {
            'parent_name': leave_request.student.parent_name,
            'student_name': leave_request.student.user.get_full_name(),
            'register_number': leave_request.student.register_number,
            'leave_type': leave_request.get_leave_type_display(),
            'from_date': leave_request.from_date,
            'to_date': leave_request.to_date,
            'number_of_days': leave_request.number_of_days,
            'reason': leave_request.reason,
            'approval_link': f"{settings.API_URL}/api/student/leaves/{leave_request.id}/parent_approve/?token={leave_request.parent_approval_token}",
            'reject_link': f"{settings.API_URL}/api/student/leaves/{leave_request.id}/parent_reject/?token={leave_request.parent_approval_token}",
            'approve_button_url': approval_url,
            'reject_button_url': reject_url,
        }
        
        # Try HTML email first, fallback to text
        try:
            html_message = render_to_string('parent_approval_email.html', context)
        except:
            html_message = None
        
        # Text message
        message = f"""
Dear {leave_request.student.parent_name},

Your ward {leave_request.student.user.get_full_name()} ({leave_request.student.register_number}) has applied for leave.

Leave Details:
- Leave Type: {leave_request.get_leave_type_display()}
- From Date: {leave_request.from_date}
- To Date: {leave_request.to_date}
- Number of Days: {leave_request.number_of_days}
- Reason: {leave_request.reason}

Please approve or reject this leave request by clicking the links below:

Approve: {context['approval_link']}
Reject: {context['reject_link']}

Or visit the portal directly: {context['approve_button_url']}

Best regards,
Student Leave Management System
        """
        
        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [leave_request.student.parent_email],
                html_message=html_message,
                fail_silently=False,
            )
        except Exception as e:
            print(f"Error sending email: {e}")

    def send_parent_notification_email(self, leave_request):
        """Notify parent about final admin decision (approved/rejected)."""
        status_text = 'Approved' if leave_request.admin_approval_status == 'approved' else 'Rejected'
        subject = f"Leave Request {status_text} - {leave_request.student.register_number}"

        context = {
            'parent_name': leave_request.student.parent_name,
            'student_name': leave_request.student.user.get_full_name(),
            'department': leave_request.student.department,
            'semester': leave_request.student.semester,
            'from_date': leave_request.from_date,
            'to_date': leave_request.to_date,
            'reason': leave_request.reason,
            'final_status': status_text,
            'admin_remarks': leave_request.admin_remarks,
        }

        # Try HTML template
        try:
            html_message = render_to_string('parent_final_notification.html', context)
        except:
            html_message = None

        # Plain text fallback
        message = f"""
Dear {leave_request.student.parent_name},

This is to inform you that the leave request for your ward {leave_request.student.user.get_full_name()} ({leave_request.student.register_number}) has been {status_text} by the administration.

Leave Details:
- Department: {leave_request.student.department}
- Semester: {leave_request.student.semester}
- From: {leave_request.from_date}
- To: {leave_request.to_date}
- Reason: {leave_request.reason}

Final Status: {status_text}

Remarks from admin: {leave_request.admin_remarks or 'N/A'}

Regards,
Student Leave Management System
        """

        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [leave_request.student.parent_email],
                html_message=html_message,
                fail_silently=False,
            )
        except Exception as e:
            print(f"Error sending final notification email: {e}")
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def my_leaves(self, request):
        """Get current student's leave requests"""
        try:
            student = Student.objects.get(user=request.user)
            leaves = LeaveRequest.objects.filter(student=student)
            serializer = self.get_serializer(leaves, many=True)
            return Response(serializer.data)
        except Student.DoesNotExist:
            return Response(
                {"error": "Student profile not found."},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def summary(self, request):
        """Get leave summary for current student"""
        try:
            student = Student.objects.get(user=request.user)
            leaves = LeaveRequest.objects.filter(student=student)
            
            summary = {
                'total_leaves_applied': leaves.count(),
                'approved_leaves': leaves.filter(admin_approval_status='approved').count(),
                'rejected_leaves': leaves.filter(admin_approval_status='rejected').count(),
                'pending_leaves': leaves.filter(admin_approval_status='pending').count(),
                'parent_pending': leaves.filter(parent_approval_status='pending').count(),
            }
            
            return Response(summary)
        except Student.DoesNotExist:
            return Response(
                {"error": "Student profile not found."},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['get', 'post'], permission_classes=[permissions.AllowAny])
    def parent_approve(self, request, pk=None):
        """Approve leave request from parent"""
        leave_request = self.get_object()
        token = request.query_params.get('token') or request.data.get('token')
        
        if not token or token != leave_request.parent_approval_token:
            return Response(
                {"error": "Invalid or missing approval token."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if leave_request.parent_approval_status != 'pending':
            return Response(
                {"error": "Leave already has parent response."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        leave_request.parent_approval_status = 'approved'
        leave_request.parent_approved_at = timezone.now()
        leave_request.parent_approved_by = leave_request.student.parent_name
        leave_request.save()
        
        serializer = self.get_serializer(leave_request)
        return Response({
            'message': 'Leave approved successfully!',
            'leave': serializer.data
        })
    
    @action(detail=True, methods=['get', 'post'], permission_classes=[permissions.AllowAny])
    def parent_reject(self, request, pk=None):
        """Reject leave request from parent"""
        leave_request = self.get_object()
        token = request.query_params.get('token') or request.data.get('token')
        
        if not token or token != leave_request.parent_approval_token:
            return Response(
                {"error": "Invalid or missing approval token."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if leave_request.parent_approval_status != 'pending':
            return Response(
                {"error": "Leave already has parent response."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        leave_request.parent_approval_status = 'rejected'
        leave_request.parent_approved_at = timezone.now()
        leave_request.parent_approved_by = leave_request.student.parent_name
        leave_request.save()
        
        serializer = self.get_serializer(leave_request)
        return Response({
            'message': 'Leave rejected successfully!',
            'leave': serializer.data
        })
    
    @action(detail=True, methods=['post'], permission_classes=[IsAdmin])
    def admin_approve(self, request, pk=None):
        """Approve leave request from admin"""
        leave_request = self.get_object()
        remarks = request.data.get('remarks', '')
        # Admin can approve directly; parent is notified after this action.
        leave_request.admin_approval_status = 'approved'
        leave_request.admin_remarks = remarks
        leave_request.admin_approved_at = timezone.now()
        leave_request.approved_by = request.user
        leave_request.save()

        # Notify parent about final decision
        try:
            self.send_parent_notification_email(leave_request)
        except Exception as e:
            print(f"Error sending parent notification: {e}")
        
        serializer = self.get_serializer(leave_request)
        return Response({
            'message': 'Leave approved successfully!',
            'leave': serializer.data
        })
    
    @action(detail=True, methods=['post'], permission_classes=[IsAdmin])
    def admin_reject(self, request, pk=None):
        """Reject leave request from admin"""
        leave_request = self.get_object()
        remarks = request.data.get('remarks', '')
        
        leave_request.admin_approval_status = 'rejected'
        leave_request.admin_remarks = remarks
        leave_request.admin_approved_at = timezone.now()
        leave_request.approved_by = request.user
        leave_request.save()

        # Notify parent about final decision
        try:
            self.send_parent_notification_email(leave_request)
        except Exception as e:
            print(f"Error sending parent notification: {e}")
        
        serializer = self.get_serializer(leave_request)
        return Response({
            'message': 'Leave rejected successfully!',
            'leave': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAdmin])
    def stats(self, request):
        """Get leave statistics for admin dashboard"""
        leaves = LeaveRequest.objects.all()
        
        stats = {
            'total_requests': leaves.count(),
            'pending_requests': leaves.filter(admin_approval_status='pending', parent_approval_status='approved').count(),
            'approved_requests': leaves.filter(admin_approval_status='approved').count(),
            'rejected_requests': leaves.filter(admin_approval_status='rejected').count(),
            'parent_pending': leaves.filter(parent_approval_status='pending').count(),
        }
        
        return Response(stats)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAdmin])
    def all_leaves(self, request):
        """Get all leave requests for admin"""
        leaves = LeaveRequest.objects.all().select_related('student__user', 'approved_by')
        serializer = self.get_serializer(leaves, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAdmin])
    def filter_by_department(self, request):
        """Filter leaves by department"""
        department = request.query_params.get('department')
        
        if not department:
            return Response(
                {"error": "Department parameter required."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        leaves = LeaveRequest.objects.filter(student__department=department)
        serializer = self.get_serializer(leaves, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAdmin])
    def filter_by_semester(self, request):
        """Filter leaves by semester"""
        semester = request.query_params.get('semester')
        
        if not semester:
            return Response(
                {"error": "Semester parameter required."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        leaves = LeaveRequest.objects.filter(student__semester=semester)
        serializer = self.get_serializer(leaves, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAdmin])
    def filter_by_status(self, request):
        """Filter leaves by status"""
        status_filter = request.query_params.get('status')
        
        if not status_filter:
            return Response(
                {"error": "Status parameter required."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        leaves = LeaveRequest.objects.filter(admin_approval_status=status_filter)
        serializer = self.get_serializer(leaves, many=True)
        return Response(serializer.data)


class UserManagementViewSet(viewsets.ViewSet):
    """ViewSet for admin to manage users and roles"""
    permission_classes = [IsAdmin]
    
    @action(detail=False, methods=['get'])
    def list_all_users(self, request):
        """Get all users with their roles"""
        users = CustomUser.objects.all().values('id', 'email', 'first_name', 'last_name', 'role', 'is_active', 'date_joined')
        return Response(list(users))
    
    @action(detail=False, methods=['post'])
    def promote_to_admin(self, request):
        """Promote a user to admin role"""
        email = request.data.get('email')
        
        if not email:
            return Response(
                {"error": "Email is required."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            return Response(
                {"error": "User not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if user.role == 'admin':
            return Response(
                {"message": f"{user.email} is already an admin."},
                status=status.HTTP_200_OK
            )
        
        # Update user role
        user.role = 'admin'
        user.is_staff = True
        user.save()
        
        return Response({
            'message': f'User {email} promoted to admin successfully!',
            'user': {
                'id': user.id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': user.role,
            }
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'])
    def demote_to_student(self, request):
        """Demote an admin to student role"""
        email = request.data.get('email')
        
        if not email:
            return Response(
                {"error": "Email is required."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            return Response(
                {"error": "User not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if user.role == 'student':
            return Response(
                {"message": f"{user.email} is already a student."},
                status=status.HTTP_200_OK
            )
        
        # Update user role
        user.role = 'student'
        user.is_staff = False
        user.is_superuser = False
        user.save()
        
        return Response({
            'message': f'User {email} demoted to student successfully!',
            'user': {
                'id': user.id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': user.role,
            }
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def get_user_by_email(self, request):
        """Get a specific user by email"""
        email = request.query_params.get('email')
        
        if not email:
            return Response(
                {"error": "Email parameter is required."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = CustomUser.objects.get(email=email)
            return Response({
                'id': user.id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': user.role,
                'is_active': user.is_active,
                'date_joined': user.date_joined,
            })
        except CustomUser.DoesNotExist:
            return Response(
                {"error": "User not found."},
                status=status.HTTP_404_NOT_FOUND
            )
