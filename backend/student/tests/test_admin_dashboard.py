
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from student.models import CustomUser, Student, LeaveRequest
import datetime

class AdminDashboardStatsTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        
        # Create Admin User
        self.admin_user = CustomUser.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='password123',
            role='admin',
            is_staff=True
        )
        
        # Create Student User
        self.student_user = CustomUser.objects.create_user(
            username='student',
            email='student@example.com',
            password='password123',
            role='student'
        )
        self.student = Student.objects.create(
            user=self.student_user,
            register_number='REG001',
            department='bca',
            semester=1,
            parent_email='parent@example.com'
        )
        
        # Create Leaves
        # 1. Approved Leave (2 days)
        LeaveRequest.objects.create(
            student=self.student,
            leave_type='medical',
            from_date=timezone.now().date(),
            to_date=timezone.now().date() + datetime.timedelta(days=1),
            reason='Sick',
            status='approved',
            approved_by=self.admin_user
        )
        
        # 2. Pending Leave
        LeaveRequest.objects.create(
            student=self.student,
            leave_type='personal',
            from_date=timezone.now().date() + datetime.timedelta(days=5),
            to_date=timezone.now().date() + datetime.timedelta(days=5),
            reason='Function',
            status='pending'
        )

    def test_dashboard_stats_access(self):
        try:
            # 1. Unauthenticated access
            url = reverse('admin-dashboard-stats')
            response = self.client.get(url)
            self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
            
            # 2. Student access (should be forbidden or 403, but IsAdmin usually allows only admin)
            self.client.force_authenticate(user=self.student_user)
            response = self.client.get(url)
            self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
            
            # 3. Admin access
            self.client.force_authenticate(user=self.admin_user)
            response = self.client.get(url)
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            
            data = response.data
            print(f"\nDEBUG_ADMIN_STATS: {data}\n")
            
            # Verify specific stats
            self.assertEqual(data['total_students'], 1)
            self.assertEqual(data['total_leaves'], 2)
            
            self.assertEqual(data['status_breakdown']['approved'], 1)
            self.assertEqual(data['status_breakdown']['pending'], 1)
            self.assertEqual(data['status_breakdown']['rejected'], 0)
            
            # Verify most frequent absentee
            expected_name = self.student_user.get_full_name() or self.student_user.username
            self.assertEqual(data['most_frequent_absentee']['name'], expected_name)
            self.assertEqual(data['most_frequent_absentee']['leave_count'], 1)
        except Exception as e:
            import traceback
            print("\nTEST_FAILURE_TRACEBACK:")
            traceback.print_exc()
            raise e
        
    def test_attendance_summary(self):
        """Test student attendance summary calculation"""
        try:
            url = reverse('attendance-summary')
            self.client.force_authenticate(user=self.student_user)
            response = self.client.get(url)
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            
            data = response.data
            # total_days should be > 0 (from 2026-01-01 to today)
            self.assertGreater(data['total_days'], 0)
            # We created 1 approved leave for 2 days (today and today+1)
            # The logic counts only days up to today. So for medical leave: 
            # start = max(today, Jan 1), end = min(today+1, today) = today.
            # So absent_days = (today - today) + 1 = 1 day.
            self.assertEqual(data['absent_days'], 1)
            self.assertEqual(data['present_days'], data['total_days'] - 1)
        except Exception as e:
            import traceback
            print("\nTEST_FAILURE_TRACEBACK:")
            traceback.print_exc()
            raise e
