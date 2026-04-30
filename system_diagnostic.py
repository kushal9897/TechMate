#!/usr/bin/env python
"""
TechMate LMS - Comprehensive System Diagnostic
Head Senior Engineer - Full System Audit
"""

import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'SMS.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.models import Student
from fees.models import StudentFee, Payment, FeeStructure
from course.models import Course, Program
from django.urls import reverse
from django.conf import settings

User = get_user_model()

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}{Colors.END}\n")

def test_pass(name, details=""):
    print(f"{Colors.GREEN}✓ PASS{Colors.END} | {name}")
    if details:
        print(f"        {details}")
    return True

def test_fail(name, error=""):
    print(f"{Colors.RED}✗ FAIL{Colors.END} | {name}")
    if error:
        print(f"        {Colors.RED}{error}{Colors.END}")
    return False

def test_warning(name, warning=""):
    print(f"{Colors.YELLOW}⚠ WARN{Colors.END} | {name}")
    if warning:
        print(f"        {warning}")
    return True

# Start diagnostic
print_header("TECHMATE LMS - HEAD SENIOR ENGINEER DIAGNOSTIC")
print(f"{Colors.BOLD}Timestamp:{Colors.END} April 30, 2026")
print(f"{Colors.BOLD}Engineer:{Colors.END} Senior Systems Architect")

all_passed = True
warnings = []

# Test 1: Database Connectivity
print_header("1. DATABASE CONNECTIVITY & INTEGRITY")

try:
    user_count = User.objects.count()
    all_passed &= test_pass("Database connection", f"{user_count} users in system")
except Exception as e:
    all_passed &= test_fail("Database connection", str(e))

try:
    student_count = Student.objects.count()
    all_passed &= test_pass("Student model", f"{student_count} students")
except Exception as e:
    all_passed &= test_fail("Student model", str(e))

try:
    program_count = Program.objects.count()
    course_count = Course.objects.count()
    all_passed &= test_pass("Academic models", f"{program_count} programs, {course_count} courses")
except Exception as e:
    all_passed &= test_fail("Academic models", str(e))

# Test 2: Fee System
print_header("2. FEE MANAGEMENT SYSTEM")

try:
    fee_count = StudentFee.objects.count()
    if fee_count > 0:
        all_passed &= test_pass("Student fees", f"{fee_count} fees assigned")
    else:
        warnings.append("No fees found - run populate_fees command")
        test_warning("Student fees", "No fees in system")
except Exception as e:
    all_passed &= test_fail("Student fees", str(e))

try:
    payment_count = Payment.objects.count()
    pending_count = StudentFee.objects.exclude(status='Paid').count()
    all_passed &= test_pass("Payment system", f"{payment_count} payments, {pending_count} pending")
except Exception as e:
    all_passed &= test_fail("Payment system", str(e))

# Test 3: Test Accounts
print_header("3. TEST ACCOUNT VALIDATION")

try:
    admin = User.objects.get(username='admin')
    all_passed &= test_pass("Admin account", f"{admin.email}")
except User.DoesNotExist:
    all_passed &= test_fail("Admin account", "Admin user not found")

try:
    test_student = User.objects.get(username='student001')
    student_profile = Student.objects.get(student=test_student)
    student_fees = StudentFee.objects.filter(student=student_profile)
    all_passed &= test_pass("Test student (student001)", 
        f"{student_profile.student.get_full_name}, {student_fees.count()} fees")
except Exception as e:
    all_passed &= test_fail("Test student", str(e))

try:
    lecturer_count = User.objects.filter(is_lecturer=True).count()
    if lecturer_count > 0:
        all_passed &= test_pass("Lecturer accounts", f"{lecturer_count} lecturers")
    else:
        warnings.append("No lecturers found")
        test_warning("Lecturer accounts", "No lecturers in system")
except Exception as e:
    all_passed &= test_fail("Lecturer accounts", str(e))

# Test 4: URL Configuration
print_header("4. URL ROUTING & VIEWS")

critical_urls = [
    ('home', 'Home page'),
    ('student_fees', 'Student fees page'),
    ('download_fee_statement', 'Fee statement download'),
]

for url_name, description in critical_urls:
    try:
        url = reverse(url_name)
        all_passed &= test_pass(f"URL: {url_name}", f"{url}")
    except Exception as e:
        all_passed &= test_fail(f"URL: {url_name}", str(e))

# Test 5: Payment Flow URLs
print_header("5. PAYMENT SYSTEM URLS")

payment_urls = [
    ('initiate_payment', {'fee_id': 1}, 'Payment initiation'),
    ('payment_method_selection', {'fee_id': 1}, 'Payment method'),
    ('online_payment_gateway', {'fee_id': 1}, 'Payment gateway'),
    ('razorpay_callback', None, 'Razorpay callback'),
]

for url_data in payment_urls:
    url_name = url_data[0]
    kwargs = url_data[1]
    description = url_data[2]
    try:
        if kwargs:
            url = reverse(url_name, kwargs=kwargs)
        else:
            url = reverse(url_name)
        all_passed &= test_pass(description, f"{url}")
    except Exception as e:
        all_passed &= test_fail(description, str(e))

# Test 6: Settings & Configuration
print_header("6. SYSTEM CONFIGURATION")

all_passed &= test_pass("Django version", f"{django.VERSION[0]}.{django.VERSION[1]}.{django.VERSION[2]}")
all_passed &= test_pass("Debug mode", f"{'ON' if settings.DEBUG else 'OFF'}")

if hasattr(settings, 'RAZORPAY_KEY_ID'):
    razorpay_enabled = getattr(settings, 'RAZORPAY_ENABLED', False)
    if razorpay_enabled:
        all_passed &= test_pass("Payment gateway", "Razorpay ENABLED")
    else:
        test_warning("Payment gateway", "Mock mode (Razorpay disabled)")
        warnings.append("Using mock payment gateway")

# Test 7: Critical Files
print_header("7. TEMPLATE FILES")

templates = [
    'templates/fees/student_fees.html',
    'templates/fees/payment_initiate.html',
    'templates/fees/payment_method.html',
    'templates/fees/online_gateway.html',
    'templates/fees/payment_success.html',
]

for template in templates:
    path = os.path.join('/Users/kushalagrawal/prj/LMS-django-', template)
    if os.path.exists(path):
        all_passed &= test_pass(template.split('/')[-1], "File exists")
    else:
        all_passed &= test_fail(template.split('/')[-1], "File not found")

# Final Summary
print_header("DIAGNOSTIC SUMMARY")

if all_passed and len(warnings) == 0:
    print(f"{Colors.GREEN}{Colors.BOLD}✅ ALL SYSTEMS OPERATIONAL{Colors.END}")
    print(f"\n{Colors.GREEN}TechMate LMS is ready for production!{Colors.END}")
    sys.exit(0)
elif all_passed and len(warnings) > 0:
    print(f"{Colors.YELLOW}{Colors.BOLD}⚠ SYSTEMS OPERATIONAL WITH WARNINGS{Colors.END}")
    print(f"\n{Colors.YELLOW}Warnings found:{Colors.END}")
    for w in warnings:
        print(f"  • {w}")
    print(f"\n{Colors.GREEN}System is functional but check warnings.{Colors.END}")
    sys.exit(0)
else:
    print(f"{Colors.RED}{Colors.BOLD}❌ CRITICAL ISSUES FOUND{Colors.END}")
    print(f"\n{Colors.RED}Please review failed tests above.{Colors.END}")
    sys.exit(1)
