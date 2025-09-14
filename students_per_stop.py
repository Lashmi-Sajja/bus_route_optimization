import json
import pandas as pd

# Load student data and routes
students_df = pd.read_csv('data_foundation/student_data.csv')
with open('data_foundation/vrp_routes.json', 'r') as f:
    routes = json.load(f)

# Count students per halt
student_counts = students_df['halt'].value_counts().to_dict()

# Create route-stop-student mapping
route_stops_students = []

for route in routes:
    route_id = route['route_id']
    locations = route['locations']
    
    for location in locations:
        # Find matching halt (exact match first, then fuzzy)
        student_count = 0
        
        # Exact match
        if location in student_counts:
            student_count = student_counts[location]
        else:
            # Check for similar names (case insensitive, partial match)
            for halt, count in student_counts.items():
                if location.upper() in halt.upper() or halt.upper() in location.upper():
                    student_count += count
        
        route_stops_students.append({
            'route_id': route_id,
            'stop_name': location,
            'student_count': student_count
        })

# Convert to DataFrame and save
result_df = pd.DataFrame(route_stops_students)
result_df.to_csv('route_stops_with_students.csv', index=False)

# Summary
print(f"Total stops across all routes: {len(result_df)}")
print(f"Stops with students: {(result_df['student_count'] > 0).sum()}")
print(f"Total students mapped: {result_df['student_count'].sum()}")
print(f"Total students in data: {len(students_df)}")

# Show stops with students
stops_with_students = result_df[result_df['student_count'] > 0].sort_values('student_count', ascending=False)
print(f"\nStops with students:")
for _, row in stops_with_students.iterrows():
    print(f"Route {row['route_id']}: {row['stop_name']} - {row['student_count']} students")

# Route summary
route_summary = result_df.groupby('route_id')['student_count'].sum().sort_values(ascending=False)
print(f"\nStudents per route:")
for route_id, count in route_summary.items():
    print(f"Route {route_id}: {count} students")
