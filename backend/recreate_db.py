import MySQLdb
import os
from dotenv import load_dotenv

load_dotenv()

# Database credentials from settings.py or .env
# DB_NAME = 'student_leave_db'
# DB_USER = 'root'
# DB_PASS = 'aljo_26.11'
# DB_HOST = 'localhost'

try:
    db = MySQLdb.connect(host="localhost", user="root", passwd="aljo_26.11")
    cursor = db.cursor()
    cursor.execute("DROP DATABASE IF EXISTS student_leave_db")
    cursor.execute("CREATE DATABASE student_leave_db")
    print("✓ Database 'student_leave_db' recreated successfully.")
    db.close()
except Exception as e:
    print(f"❌ Error recreating database: {e}")
