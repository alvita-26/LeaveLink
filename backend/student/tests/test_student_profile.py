from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from student.models import CustomUser, Student

class StudentProfileTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        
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
        
        # URL for 'me' endpoint - assuming it's under /students/me/
        # Check urls.py or reverse logic. Based on viewset it is likely student-me
        self.me_url = reverse('student-me') 

    def test_student_can_view_own_profile(self):
        """Student should be able to view their own profile"""
        self.client.force_authenticate(user=self.student_user)
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['register_number'], 'REG001')

    def test_student_can_update_allowed_fields(self):
        """Student should be able to update phone and parent details"""
        self.client.force_authenticate(user=self.student_user)
        payload = {
            'phone_number': '9999999999',
            'parent_name': 'New Parent Name',
            'parent_phone': '8888888888'
        }
        response = self.client.patch(self.me_url, payload)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.student_profile.refresh_from_db()
        self.assertEqual(self.student_profile.phone_number, '9999999999')
        self.assertEqual(self.student_profile.parent_name, 'New Parent Name')
        self.assertEqual(self.student_profile.parent_phone, '8888888888')

    def test_student_cannot_update_restricted_fields(self):
        """Student should NOT be able to update register number or department"""
        self.client.force_authenticate(user=self.student_user)
        payload = {
            'register_number': 'HACKED001',
            'department': 'hacked',
            'semester': 8
        }
        # Serializer should just ignore these read-only fields, not raise error, 
        # but the DB should remain unchanged.
        response = self.client.patch(self.me_url, payload)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.student_profile.refresh_from_db()
        # Verify fields are UNCHANGED
        self.assertEqual(self.student_profile.register_number, 'REG001')
        self.assertEqual(self.student_profile.department, 'bca')
        self.assertEqual(self.student_profile.semester, 1)

    def test_unauthenticated_access_denied(self):
        """Unauthenticated user cannot access profile"""
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
