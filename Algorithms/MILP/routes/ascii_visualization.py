#!/usr/bin/env python3
"""
Create ASCII visualization of evening routes
"""

import pandas as pd

def create_ascii_visualization():
    """Create ASCII charts for route visualization."""
    
    students_df = pd.read_csv("data_foundation/student_data.csv")
    route_groups = students_df.groupby('route')
    
    print("🚌 EVENING DROP-OFF ROUTES VISUALIZATION")
    print("=" * 60)
    
    # Students per route bar chart
    print("\n📊 STUDENTS PER ROUTE")
    print("-" * 40)
    
    max_students = 0
    route_data = []
    
    for route_id, group in route_groups:
        total_students = len(group)
        buses_needed = (total_students + 39) // 40
        route_data.append((route_id, total_students, buses_needed))
        max_students = max(max_students, total_students)
    
    # Create bar chart
    for route_id, students, buses in route_data:
        bar_length = int((students / max_students) * 30)
        bar = "█" * bar_length
        bus_indicator = "🚌" * buses
        print(f"Route {route_id:2d} │{bar:<30}│ {students:2d} students {bus_indicator}")
    
    print("-" * 40)
    
    # Bus requirement summary
    print("\n🚍 BUS REQUIREMENTS")
    print("-" * 30)
    
    single_bus_routes = [r for r, s, b in route_data if b == 1]
    double_bus_routes = [r for r, s, b in route_data if b == 2]
    
    print(f"Single Bus Routes ({len(single_bus_routes)}): {single_bus_routes}")
    print(f"Double Bus Routes ({len(double_bus_routes)}): {double_bus_routes}")
    print(f"Total Buses Needed: {sum(b for r, s, b in route_data)}")
    
    # Top stops summary
    print("\n🎯 TOP STUDENT DESTINATIONS")
    print("-" * 35)
    
    all_stops = students_df['halt'].value_counts().head(10)
    for i, (stop, count) in enumerate(all_stops.items(), 1):
        print(f"{i:2d}. {stop[:25]:<25} ({count:2d} students)")
    
    # Route efficiency
    print("\n📈 ROUTE EFFICIENCY")
    print("-" * 25)
    
    total_students = len(students_df)
    total_buses = sum(b for r, s, b in route_data)
    capacity_utilization = (total_students / (total_buses * 40)) * 100
    
    print(f"Total Students: {total_students}")
    print(f"Total Buses: {total_buses}")
    print(f"Capacity Utilization: {capacity_utilization:.1f}%")
    
    # Visual capacity indicator
    util_bars = int(capacity_utilization / 5)
    util_visual = "█" * util_bars + "░" * (20 - util_bars)
    print(f"Utilization: [{util_visual}] {capacity_utilization:.1f}%")

if __name__ == "__main__":
    create_ascii_visualization()
