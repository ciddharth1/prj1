#!/usr/bin/env python
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib.auth import get_user_model
from volunteer_management.models import Volunteer, VolunteerTask, TaskAssignment

User = get_user_model()

print("=== Volunteer Management System Test ===\n")

# Test 1: Check users
print("1. Available Users:")
users = User.objects.all()[:10]
for u in users:
    is_ngo = getattr(u, 'is_ngo', False)
    has_volunteer = hasattr(u, 'volunteer_profile')
    print(f"   - {u.username}: NGO={is_ngo}, Staff={u.is_staff}, Volunteer={has_volunteer}")

# Test 2: Check volunteers
print(f"\n2. Volunteers: {Volunteer.objects.count()} total")
volunteers = Volunteer.objects.all()[:5]
for v in volunteers:
    print(f"   - {v.user.username}: {v.skills}, Active={v.is_active}")

# Test 3: Check tasks
print(f"\n3. Tasks: {VolunteerTask.objects.count()} total")
tasks = VolunteerTask.objects.all()[:5]
for t in tasks:
    print(f"   - {t.title}: {t.status}, Priority={t.priority}")

# Test 4: Check assignments
print(f"\n4. Assignments: {TaskAssignment.objects.count()} total")
assignments = TaskAssignment.objects.all()[:5]
for a in assignments:
    status = "Completed" if a.completed_at else "Accepted" if a.accepted_at else "Pending"
    print(f"   - {a.volunteer.user.username} -> {a.task.title}: {status}")

print("\n=== Test Complete ===")
