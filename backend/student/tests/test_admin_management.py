from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from student.models import CustomUser, Student, LeaveRequest
from datetime import date, timedelta
from django.core import mail

@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class AdminUserManagementTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        
        # Create Admin User
        self.admin_user = CustomUser.objects.create_user(
            username='admin@test.com',
            email='admin@test.com',
            password='adminpassword',
            role='admin',
            first_name='Admin',
            last_name='User'
        )
        
        # Create Student User
        self.student_user = CustomUser.objects.create_user(
            username='student@test.com',
            email='student@test.com',
            password='studentpassword',
            role='student',
            first_name='Student',
            last_name='User'
        )
        
        self.student_profile = Student.objects.create(
            user=self.student_user,
            register_number='REG001',
            phone_number='1234567890',
            department='bca',
            semester=1,
            parent_name='Parent One',
            parent_email='parent@test.com',
            parent_phone='9876543210'
        )
        
        # Create another student for data isolation testing
        self.other_student_user = CustomUser.objects.create_user(
            username='other@test.com',
            email='other@test.com',
            password='otherpassword',
            role='student'
        )
        self.other_student_profile = Student.objects.create(
            user=self.other_student_user,
            register_number='REG002',
            phone_number='1112223333',
            department='bba',
            semester=2,
            parent_name='Parent Two',
            parent_email='parent2@test.com'
        )
        
        self.list_url = reverse('student-list')
        self.detail_url = reverse('student-detail', args=[self.student_profile.id])

    def test_admin_can_list_students(self):
        """Admin should be able to list all students"""
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_student_cannot_list_students(self):
        """Student should NOT be able to list students"""
        self.client.force_authenticate(user=self.student_user)
        response = self.client.get(self.list_url)
        # Should be 403 Forbidden
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_retrieve_student_details(self):
        """Admin should be able to view specific student details"""
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['register_number'], 'REG001')
        self.assertEqual(response.data['parent_email'], 'parent@test.com')

    def test_admin_can_update_student_details(self):
        """Admin should be able to update specific student details"""
        self.client.force_authenticate(user=self.admin_user)
        # Payload must match serializer (flat for fields with source)
        payload = {
            'parent_phone': '9998887777',
            'semester': 2,
            'first_name': 'UpdatedFirst' 
        }
        response = self.client.patch(self.detail_url, payload, format='json')
        if response.status_code != 200:
            print(f"Update failed: {response.data}")
            
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.student_profile.refresh_from_db()
        self.student_user.refresh_from_db()
        
        self.assertEqual(self.student_profile.parent_phone, '9998887777')
        self.assertEqual(self.student_profile.semester, 2)
        self.assertEqual(self.student_user.first_name, 'UpdatedFirst')

    def test_student_cannot_update_other_profile(self):
        """Student should NOT be able to update valid profile"""
        self.client.force_authenticate(user=self.student_user)
        payload = {'semester': 5}
        response = self.client.patch(self.detail_url, payload)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class EmailNotificationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin_user = CustomUser.objects.create_user(
            username='admin@test.com', email='admin@test.com', password='admin', role='admin'
        )
        self.student_user = CustomUser.objects.create_user(
            username='student@test.com', email='student@test.com', password='student', role='student'
        )
        self.student_profile = Student.objects.create(
            user=self.student_user,
            register_number='REG_EMAIL',
            phone_number='0000000000',
            department='bca',
            semester=1,
            parent_name='Parent Email',
            parent_email='target_parent@test.com'
        )
        self.leave_request = LeaveRequest.objects.create(
            student=self.student_profile,
            leave_type='medical',
            from_date=date.today(),
            to_date=date.today() + timedelta(days=2),
            reason='Sick',
            status='pending'
        )
        self.approve_url = reverse('leave-admin-approve', args=[self.leave_request.id])
        self.reject_url = reverse('leave-admin-reject', args=[self.leave_request.id])

    def test_admin_approve_sends_email(self):
        """Admin approval should send email to parent"""
        self.client.force_authenticate(user=self.admin_user)
        mail.outbox = [] # Clear outbox
        
        response = self.client.post(self.approve_url, {'remarks': 'Get well soon'})
        if not response.data.get('email_sent'):
            print("Email not sent. Response:", response.data)
            
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data.get('email_sent'))
        
        # Verify email
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Approved', mail.outbox[0].subject)
        self.assertIn('target_parent@test.com', mail.outbox[0].to)

    def test_admin_reject_sends_email(self):
        """Admin rejection should send email to parent"""
        self.client.force_authenticate(user=self.admin_user)
        mail.outbox = [] 
        
        response = self.client.post(self.reject_url, {'remarks': 'Not valid'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify email
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Rejected', mail.outbox[0].subject)
