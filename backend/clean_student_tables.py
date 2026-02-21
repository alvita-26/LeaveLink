import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.db import connection

# Drop only the student-related tables
tables_to_drop = [
    'student_student',
    'student_leaverequest', 
    'student_customuser_groups',
    'student_customuser_user_permissions',
    'student_customuser'
]

with connection.cursor() as cursor:
    cursor.execute("SET FOREIGN_KEY_CHECKS=0")
    for table in tables_to_drop:
        cursor.execute(f"DROP TABLE IF EXISTS `{table}`")
        print(f"✓ Dropped table: {table}")
    cursor.execute("SET FOREIGN_KEY_CHECKS=1")
    
    # Also clear the migration records
    cursor.execute("DELETE FROM django_migrations WHERE app='student'")
    print("✓ Cleared student migration records")

print("\nNow run: python manage.py migrate")
