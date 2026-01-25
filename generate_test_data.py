#!/usr/bin/env python3
"""Generate larger test dataset for generic system"""

import csv
import random

# Areas around a typical college
areas = [
    'Kondapur', 'Gachibowli', 'Hitech City', 'Madhapur', 'Kukatpally',
    'Miyapur', 'Bachupally', 'Nizampet', 'Pragathi Nagar', 'KPHB',
    'Madinaguda', 'Hafeezpet', 'Chandanagar', 'Lingampally', 'Nallagandla'
]

departments = ['CSE', 'ECE', 'MECH', 'CIVIL', 'EEE', 'IT', 'CHEM']
years = [1, 2, 3, 4]

# Generate 150 students
students = []
for i in range(1, 151):
    student = {
        'student_id': f'S{i:03d}',
        'student_name': f'Student {i}',
        'pickup_location': random.choice(areas),
        'year': random.choice(years),
        'department': random.choice(departments)
    }
    students.append(student)

# Write to CSV
with open('test_data/large_college_students.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['student_id', 'student_name', 'pickup_location', 'year', 'department'])
    writer.writeheader()
    writer.writerows(students)

print(f"Generated {len(students)} students across {len(areas)} areas")
