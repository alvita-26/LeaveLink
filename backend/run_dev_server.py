#!/usr/bin/env python
import os
import sys
import subprocess

# Change to backend directory
backend_dir = r"C:\Users\lenovo\OneDrive\Desktop\Student_Leave_Management\backend"
os.chdir(backend_dir)

# Run Django server
subprocess.run([sys.executable, "manage.py", "runserver", "--noreload", "0.0.0.0:8000"])
