from rest_framework import viewsets, status, permissions
import datetime
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework import serializers
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from .models import CustomUser, StudentProfile, LeaveRequest, Attendance
from .serializers import (
    CustomUserSerializer,
    StudentRegistrationSerializer,
    StudentListSerializer,
    StudentDetailSerializer,
    StudentSelfUpdateSerializer,
    LeaveRequestSerializer,
    AdminCreateStudentSerializer,
    ChangePasswordSerializer,
    AttendanceSerializer,
)

# PDF Generation imports
from xhtml2pdf import pisa
from django.http import HttpResponse
from django.template.loader import render_to_string, get_template
import datetime
import io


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
    queryset = StudentProfile.objects.all()
    serializer_class = StudentRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        return Response(
            {"error": "Public registration is disabled. Please contact Admin."},
            status=status.HTTP_403_FORBIDDEN
        )


class LoginViewSet(viewsets.ViewSet):
    """Handle user login"""
    permission_classes = [permissions.AllowAny]
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        import traceback
        email = request.data.get('email')
        password = request.data.get('password')
        # Debug logging for troubleshooting frontend login issues
        try:
            print(f"[LOGIN ATTEMPT] email={email} remote={request.META.get('REMOTE_ADDR')} payload_keys={list(request.data.keys())}")
        except Exception:
            print("[LOGIN ATTEMPT] could not log request details")
        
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
        except Exception as e:
            print(f"[LOGIN ERROR] user lookup error: {e}")
            traceback.print_exc()
            return Response({"error": "Server error during login."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        
        if not user.check_password(password):
            print(f"[LOGIN FAILED] password mismatch for user id={user.id} email={email}")
            return Response(
                {"error": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED
            )
        else:
            print(f"[LOGIN SUCCESS] user id={user.id} email={email}")
        
        # Generate or get token
        token, _ = Token.objects.get_or_create(user=user)
        
        response_data = {
            'token': token.key,
            'user': CustomUserSerializer(user).data,
        }
        
        if user.role == 'student':
            try:
                student = StudentProfile.objects.get(user=user)
                response_data['student'] = StudentDetailSerializer(student).data
                response_data['must_change_password'] = student.must_change_password
            except StudentProfile.DoesNotExist:
                # No student profile; continue without student data
                print(f"[LOGIN WARNING] No Student profile for user id={user.id} email={email}")
            except Exception as e:
                print(f"[LOGIN ERROR] fetching student profile: {e}")
                traceback.print_exc()
                return Response({"error": "Server error during login."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response(response_data)


class StudentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing student profiles"""
    queryset = StudentProfile.objects.all()
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'update', 'partial_update', 'destroy']:
            return [IsAdmin()]
        elif self.action == 'me':
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated()]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return StudentListSerializer
        elif self.action in ['update', 'partial_update']:
            return StudentAdminUpdateSerializer
        return StudentDetailSerializer
    
    def perform_destroy(self, instance):
        """Delete associated user when student is deleted - ensuring deep delete"""
        user = instance.user
        instance.delete()
        user.delete()
    
    @action(detail=False, methods=['post'], permission_classes=[IsAdmin])
    def create_student(self, request):
        """Action for admin to create a student"""
        serializer = AdminCreateStudentSerializer(data=request.data)
        if serializer.is_valid():
            student = serializer.save()
            return Response(StudentDetailSerializer(student).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'], permission_classes=[IsAdmin])
    def reset_password(self, request, pk=None):
        """Reset student password to a temporary one"""
        student = self.get_object()
        new_password = request.data.get('password')
        if not new_password:
            return Response({"error": "Password is required."}, status=status.HTTP_400_BAD_REQUEST)
        
        user = student.user
        user.set_password(new_password)
        user.save()
        
        student.must_change_password = True
        student.save()
        
        return Response({"message": "Password reset successfully."})

    @action(detail=False, methods=['get'], permission_classes=[IsStudent])
    def attendance_pdf(self, request):
        """Generate attendance PDF for the current student"""
        try:
            student = StudentProfile.objects.get(user=request.user)
            return self._generate_pdf_response(student)
        except StudentProfile.DoesNotExist:
            return Response({"error": "Student profile not found"}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['get'], permission_classes=[IsAdmin])
    def student_attendance_pdf(self, request, pk=None):
        """Generate attendance PDF for any student (Admin only)"""
        student = self.get_object()
        return self._generate_pdf_response(student)

    def _generate_pdf_response(self, student):
        """Helper to generate PDF response"""
        # Academic year settings
        academic_start = datetime.date(2026, 1, 1)
        today = timezone.now().date()
        
        if today < academic_start:
            return Response({"error": "Academic year has not started yet."}, status=status.HTTP_400_BAD_REQUEST)

        # 1. Fetch Attendance Records & Leaves
        attendance_dict = {
            rec.date: rec 
            for rec in Attendance.objects.filter(student=student, date__range=[academic_start, today])
        }
        
        leaves = LeaveRequest.objects.filter(
            student=student,
            status='approved',
            from_date__lte=today,
            to_date__gte=academic_start
        )

        # 2. Build Daily Logs
        daily_logs = []
        present_count = 0
        absent_count = 0
        
        current_date = academic_start
        while current_date <= today:
            # Skip Sundays (optional, but usually no classes)
            # if current_date.weekday() == 6:
            #     current_date += datetime.timedelta(days=1)
            #     continue
                
            record = attendance_dict.get(current_date)
            status_val = 'present'
            remarks = "-"
            
            if record:
                status_val = record.status
                remarks = record.remarks
                if status_val == 'present':
                    present_count += 1
                else:
                    absent_count += 1
            else:
                # Check for approved leave
                leave_on_date = leaves.filter(from_date__lte=current_date, to_date__gte=current_date).first()
                if leave_on_date:
                    status_val = 'absent'
                    remarks = f"Leave: {leave_on_date.get_leave_type_display()} ({leave_on_date.reason})"
                    absent_count += 1
                else:
                    # Default to present if no record and no leave (or absent without leave?)
                    # Requirements say: "If absent without leave -> show 'Unapproved Absence'"
                    # This implies we only know it's "Absent" if there's a record.
                    # For this demo, let's assume if no record, they are present.
                    status_val = 'present'
                    present_count += 1
            
            daily_logs.append({
                'date': current_date,
                'status': status_val,
                'remarks': remarks
            })
            current_date += datetime.timedelta(days=1)

        total_working_days = len(daily_logs)
        attendance_percentage = round((present_count / total_working_days * 100), 2) if total_working_days > 0 else 0

        context = {
            'student': student,
            'summary': {
                'total_working_days': total_working_days,
                'present_days': present_count,
                'absent_days': absent_count,
                'attendance_percentage': attendance_percentage,
            },
            'attendance_records': daily_logs,
            'leaves': leaves,
            'generated_date': timezone.now(),
            'academic_year': "2025-2026",
        }
        
        # Render HTML
        html_string = render_to_string('student/attendance_report.html', context)
        
        # Generate PDF using xhtml2pdf
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="attendance_report_{student.register_number}.pdf"'
        
        # Create a file-like object to receive PDF data
        result = io.BytesIO()
        pisa_status = pisa.CreatePDF(
            html_string,                # the HTML to convert
            dest=response               # file handle to receive result
        )
        
        if pisa_status.err:
            return Response({"error": "PDF generation failed"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
        return response

    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def change_password(self, request):
        """Force password change for student"""
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            if not user.check_password(serializer.validated_data['old_password']):
                return Response({"old_password": ["Wrong password."]}, status=status.HTTP_400_BAD_REQUEST)
            
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            
            # Update flag in student profile
            try:
                student = StudentProfile.objects.get(user=user)
                student.must_change_password = False
                student.save()
            except StudentProfile.DoesNotExist:
                pass
                
            return Response({"message": "Password changed successfully."})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LeaveRequestViewSet(viewsets.ModelViewSet):
    """ViewSet for managing leave requests"""
    serializer_class = LeaveRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_permissions(self):
        """Set permissions per action"""
        if self.action in ['create', 'perform_create', 'my_leaves', 'summary', 'attendance_summary', 'leave_calendar']:
            # Students only for creating and viewing their own leaves
            return [permissions.IsAuthenticated()]
        elif self.action in ['admin_approve', 'admin_reject', 'stats', 'dashboard_stats', 'all_leaves', 'filter_by_department', 'filter_by_semester', 'filter_by_status']:
            # Admin only for these actions
            return [IsAdmin()]
        return [permissions.IsAuthenticated()]
    
    def create(self, request, *args, **kwargs):
        """Override create to log incoming requests"""
        print(f"\n[LEAVE REQUEST] User: {request.user.email if request.user else 'Anonymous'}")
        print(f"[LEAVE REQUEST] Headers: {dict(request.headers)}")
        print(f"[LEAVE REQUEST] Data: {request.data}")
        print(f"[LEAVE REQUEST] Content-Type: {request.content_type}")
        
        return super().create(request, *args, **kwargs)
    
    def get_queryset(self):
        """Return leaves based on user role"""
        user = self.request.user
        
        if user.role == 'admin':
            return LeaveRequest.objects.all().select_related('student__user', 'approved_by')
        elif user.role == 'student':
            try:
                student = StudentProfile.objects.get(user=user)
                return LeaveRequest.objects.filter(student=student)
            except StudentProfile.DoesNotExist:
                return LeaveRequest.objects.none()
        
        return LeaveRequest.objects.none()
    
    def perform_create(self, serializer):
        """Create a leave request for the current student"""
        import traceback
        print(f"\n[LEAVE CREATE] User: {self.request.user.email}")
        print(f"[LEAVE CREATE] Request data: {self.request.data}")
        
        try:
            student = StudentProfile.objects.get(user=self.request.user)
            print(f"[LEAVE CREATE] Found student: {student.register_number}")
            
            # Validate serializer
            if not serializer.is_valid():
                print(f"[LEAVE CREATE ERROR] Serializer validation failed: {serializer.errors}")
                raise serializers.ValidationError(serializer.errors)
            
            print(f"[LEAVE CREATE] Validated data: {serializer.validated_data}")
            
            leave_request = serializer.save(student=student)
            print(f"[LEAVE CREATE SUCCESS] Created leave: {leave_request.id}")
            
        except StudentProfile.DoesNotExist:
            print(f"[LEAVE CREATE ERROR] No Student profile for user id={self.request.user.id}")
            raise serializers.ValidationError("Student profile not found. Please complete your profile.")
        except Exception as e:
            print(f"[LEAVE CREATE ERROR] Exception: {e}")
            traceback.print_exc()
            raise
    
    def send_parent_notification_email(self, leave_request):
        """Notify parent about final admin decision (approved/rejected)."""
        status_text = 'Approved' if leave_request.status == 'approved' else 'Rejected'
        student_name = leave_request.student.user.get_full_name()
        register_number = leave_request.student.register_number
        
        subject = f"📢 Leave Request Status Update – {student_name}"

        # Plain text message
        message = f"""
Dear Parent,

This is to inform you that the leave request submitted by your child {student_name} ({register_number}) has been {status_text} by the college administration.

Leave Details:

From: {leave_request.from_date}

To: {leave_request.to_date}

Reason: {leave_request.reason}

Status: {status_text}

Remarks: {leave_request.remarks or 'N/A'}

Regards,
College Administration
        """

        try:
            print(f"[EMAIL] Sending email to {leave_request.student.parent_email}...")
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [leave_request.student.parent_email],
                fail_silently=False,
            )
            print(f"[EMAIL] Email sent successfully to {leave_request.student.parent_email}")
        except Exception as e:
            print(f"[EMAIL ERROR] Error sending final notification email: {e}")
            # We don't raise here to avoid rolling back the transaction if email fails
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def my_leaves(self, request):
        """Get current student's leave requests"""
        try:
            student = StudentProfile.objects.get(user=request.user)
            leaves = LeaveRequest.objects.filter(student=student)
            serializer = self.get_serializer(leaves, many=True)
            return Response(serializer.data)
        except StudentProfile.DoesNotExist:
            print(f"[WARNING] No Student profile for user id={request.user.id} email={request.user.email}")
            return Response([])
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def summary(self, request):
        """Get leave summary for current student"""
        try:
            student = StudentProfile.objects.get(user=request.user)
            leaves = LeaveRequest.objects.filter(student=student)
            
            summary = {
                'total_leaves_applied': leaves.count(),
                'approved_leaves': leaves.filter(status='approved').count(),
                'rejected_leaves': leaves.filter(status='rejected').count(),
                'pending_leaves': leaves.filter(status='pending').count(),
            }
            
            return Response(summary)
        except StudentProfile.DoesNotExist:
            print(f"[WARNING] No Student profile for user id={request.user.id} email={request.user.email}")
            return Response({
                'total_leaves_applied': 0,
                'approved_leaves': 0,
                'rejected_leaves': 0,
                'pending_leaves': 0,
            })
            
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def attendance_summary(self, request):
        """Calculate attendance summary for the current student"""
        try:
            student = StudentProfile.objects.get(user=request.user)
            
            # Academic start date (defaulting to Jan 1st, 2026)
            # In a real app, this could be configuration-based
            academic_start = datetime.date(2026, 1, 1)
            today = timezone.now().date()
            
            if today < academic_start:
                return Response({
                    "total_days": 0,
                    "present_days": 0,
                    "absent_days": 0
                })
            
            total_days = (today - academic_start).days + 1
            
            # Fetch approved leaves that started in this academic year
            approved_leaves = LeaveRequest.objects.filter(
                student=student,
                status='approved',
                from_date__gte=academic_start
            )
            
            absent_days = 0
            for leave in approved_leaves:
                # Count only days up to today
                start = max(leave.from_date, academic_start)
                end = min(leave.to_date, today)
                if start <= end:
                    absent_days += (end - start).days + 1
            
            present_days = max(0, total_days - absent_days)
            
            return Response({
                "total_days": total_days,
                "present_days": present_days,
                "absent_days": absent_days
            })
        except StudentProfile.DoesNotExist:
            return Response({
                "total_days": 0,
                "present_days": 0,
                "absent_days": 0,
                "error": "Student profile not found"
            })
    
    @action(detail=True, methods=['post'], permission_classes=[IsAdmin])
    def admin_approve(self, request, pk=None):
        """Approve leave request from admin"""
        leave_request = self.get_object()
        remarks = request.data.get('remarks', '')
        
        leave_request.status = 'approved'
        leave_request.remarks = remarks
        leave_request.approved_at = timezone.now()
        leave_request.approved_by = request.user
        leave_request.save()

        # Notify parent about final decision
        email_sent = False
        try:
            self.send_parent_notification_email(leave_request)
            email_sent = True
        except Exception as e:
            print(f"Error sending parent notification: {e}")
        
        serializer = self.get_serializer(leave_request)
        return Response({
            'message': 'Leave approved successfully!',
            'email_sent': email_sent,
            'leave': serializer.data
        })
    
    @action(detail=True, methods=['post'], permission_classes=[IsAdmin])
    def admin_reject(self, request, pk=None):
        """Reject leave request from admin"""
        leave_request = self.get_object()
        remarks = request.data.get('remarks', '')
        
        leave_request.status = 'rejected'
        leave_request.remarks = remarks
        leave_request.approved_at = timezone.now()
        leave_request.approved_by = request.user
        leave_request.save()

        # Notify parent about final decision
        email_sent = False
        try:
            self.send_parent_notification_email(leave_request)
            email_sent = True
        except Exception as e:
            print(f"Error sending parent notification: {e}")
        
        serializer = self.get_serializer(leave_request)
        return Response({
            'message': 'Leave rejected successfully!',
            'email_sent': email_sent,
            'leave': serializer.data
        })

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def leave_calendar(self, request):
        """Get leave requests formatted for FullCalendar"""
        try:
            student = StudentProfile.objects.get(user=request.user)
            # Fetch approved and pending leaves
            leaves = LeaveRequest.objects.filter(
                student=student,
                status__in=['approved', 'pending']
            )
            
            events = []
            for leave in leaves:
                # FullCalendar's 'end' date is exclusive, so we add 1 day
                from datetime import timedelta
                end_date = leave.to_date + timedelta(days=1)
                
                events.append({
                    'id': leave.id,
                    'title': f"{leave.get_leave_type_display()}",
                    'start': leave.from_date.isoformat(),
                    'end': end_date.isoformat(),
                    'status': leave.status,
                    'reason': leave.reason,
                    'type': leave.leave_type
                })
            
            return Response(events)
        except StudentProfile.DoesNotExist:
            return Response([], status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAdmin])
    def dashboard_stats(self, request):
        """Get comprehensive analytics for admin dashboard"""
        from django.db.models import Count, Q
        
        # 1. Total StudentProfile
        total_students = StudentProfile.objects.count()
        
        # 2. Total Leaves
        leaves = LeaveRequest.objects.all()
        total_leaves = leaves.count()
        
        # 3. Status Breakdown
        status_breakdown = {
            'pending': leaves.filter(status='pending').count(),
            'approved': leaves.filter(status='approved').count(),
            'rejected': leaves.filter(status='rejected').count(),
        }
        
        # 4. Most Frequent Absentee (Approved Leaves)
        most_frequent = StudentProfile.objects.annotate(
            approved_count=Count('leave_requests', filter=Q(leave_requests__status='approved'))
        ).order_by('-approved_count').first()
        
        if most_frequent:
            user = most_frequent.user
            name = user.get_full_name() or user.username
            leave_count = most_frequent.approved_count
        else:
            name = "N/A"
            leave_count = 0
            
        absentee_data = {
            'name': name,
            'leave_count': leave_count
        }
        
        # 5. Students Below 75% Attendance
        # For simplicity, we assume an academic year start date
        academic_start = datetime.date(2026, 1, 1)
        today = timezone.now().date()
        total_working_days = max(1, (today - academic_start).days + 1)
        
        students_below_75 = 0
        all_students = StudentProfile.objects.all()
        
        for student in all_students:
            # Calculate total approved leave days for this sStudentProfile
            student_leaves = LeaveRequest.objects.filter(
                student=student,
                status='approved',
                from_date__gte=academic_start
            )
            
            absent_days = 0
            for l in student_leaves:
                start = max(l.from_date, academic_start)
                end = min(l.to_date, today)
                if start <= end:
                    absent_days += (end - start).days + 1
            
            present_days = max(0, total_working_days - absent_days)
            attendance_percent = (present_days / total_working_days) * 100
            
            if attendance_percent < 75:
                students_below_75 += 1
        
        return Response({
            'total_students': total_students,
            'total_leaves': total_leaves,
            'status_breakdown': status_breakdown,
            'most_frequent_absentee': absentee_data,
            'below_75_count': students_below_75
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAdmin])
    def stats(self, request):
        """Get leave statistics for admin dashboard"""
        leaves = LeaveRequest.objects.all()
        total_students = StudentProfile.objects.count()
        
        stats = {
            'total_students': total_students,
            'total_requests': leaves.count(),
            'pending_requests': leaves.filter(status='pending').count(),
            'approved_requests': leaves.filter(status='approved').count(),
            'rejected_requests': leaves.filter(status='rejected').count(),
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
        
        leaves = LeaveRequest.objects.filter(status=status_filter)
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
