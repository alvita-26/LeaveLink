#!/usr/bin/env python
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from student.models import CustomUser, Student

print("=== All Users and Their Student Profiles ===\n")
users = CustomUser.objects.all()
for u in users:
    has_student = False
    student_info = "NO STUDENT PROFILE"
    try:
        s = Student.objects.get(user=u)
        has_student = True
        student_info = f"Register#: {s.register_number}, Dept: {s.department}, Semester: {s.semester}"
    except Student.DoesNotExist:
        pass
    
    print(f"User ID: {u.id}")
    print(f"  Email: {u.email}")
    print(f"  Role: {u.role}")
    print(f"  Student: {student_info}\n")
