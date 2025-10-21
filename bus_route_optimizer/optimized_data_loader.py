"""Optimized data loader using pre-computed travel_matrix.json"""
import json
import numpy as np
from pathlib import Path

def load_travel_matrix_data():
    """Load ALL data from travel_matrix.json - fastest approach"""
    print("📊 Loading optimized data from travel_matrix.json...")
    
    # Load travel matrix
    with open('travel_matrix.json', 'r') as f:
        matrix_data = json.load(f)
    
    locations = matrix_data['locations']
    distance_matrix = matrix_data['distance_matrix']
    
    print(f"   Locations: {len(locations)}")
    print(f"   Matrix size: {len(distance_matrix)}x{len(distance_matrix[0])}")
    
    # Load existing student demand where available
    try:
        # Look in current folder first, then BRO folder
        student_file = None
        for path in ['student_data.csv', '../BRO/data/student_data.csv']:
            if Path(path).exists():
                student_file = path
                break
        
        student_demand = {}
        if student_file:
            with open(student_file, 'r') as f:
                next(f)  # Skip header
                for line in f:
                    parts = line.strip().split(',')
                    if len(parts) >= 5:
                        halt = parts[4].strip('"')
                        primary_halt = halt.split(',')[0].strip()
                        student_demand[primary_halt] = student_demand.get(primary_halt, 0) + 1
        
        print(f"   Student demand loaded for {len(student_demand)} stops")
    except Exception as e:
        print(f"   Warning: Could not load student data: {e}")
        student_demand = {}
    
    # Map locations to student demands
    demands = [0] * len(locations)
    total_students = 0
    TARGET_STUDENTS = 588
    
    # Find depot index (Central Depot or BVRITH)
    depot_idx = 0
    for i, loc in enumerate(locations):
        if 'depot' in loc.lower() or 'bvrith' in loc.lower():
            depot_idx = i
            break
    
    # First pass: assign known student demands
    known_demand_total = 0
    location_mapping = {}
    
    for i, location in enumerate(locations):
        if i == depot_idx:
            continue
            
        # Try to match location with student data
        matched = False
        for student_stop, demand in student_demand.items():
            # Flexible matching
            if (student_stop.upper() in location.upper() or 
                location.upper() in student_stop.upper() or
                student_stop.replace(' ', '').upper() in location.replace(' ', '').upper()):
                demands[i] = demand
                known_demand_total += demand
                location_mapping[location] = student_stop
                matched = True
                break
        
        if not matched:
            # Check for partial matches
            for student_stop, demand in student_demand.items():
                words = student_stop.upper().split()
                if any(word in location.upper() for word in words if len(word) > 3):
                    demands[i] = min(demand, 15)  # Cap at 15 for partial matches
                    known_demand_total += demands[i]
                    location_mapping[location] = f"{student_stop} (partial)"
                    break
    
    print(f"   Known student demand: {known_demand_total} students")
    
    # Second pass: distribute remaining students
    remaining_students = TARGET_STUDENTS - known_demand_total
    stops_without_demand = [i for i in range(len(locations)) 
                           if i != depot_idx and demands[i] == 0]
    
    if remaining_students > 0 and stops_without_demand:
        students_per_stop = max(1, remaining_students // len(stops_without_demand))
        extra_students = remaining_students % len(stops_without_demand)
        
        np.random.seed(42)  # Deterministic
        for i, stop_idx in enumerate(stops_without_demand):
            base_demand = students_per_stop
            if i < extra_students:
                base_demand += 1
            demands[stop_idx] = base_demand
    
    # Final adjustment to exactly 588
    total_students = sum(demands)
    if total_students > TARGET_STUDENTS:
        excess = total_students - TARGET_STUDENTS
        for i in reversed(stops_without_demand):
            if excess <= 0:
                break
            reduction = min(demands[i], excess)
            demands[i] -= reduction
            excess -= reduction
    
    total_students = sum(demands)
    
    # Load bus capacities
    try:
        # Look in current folder first, then BRO folder
        capacity_file = None
        for path in ['routeCapacityDistribution', '../BRO/data/routeCapacityDistribution']:
            if Path(path).exists():
                capacity_file = path
                break
        
        capacities = []
        if capacity_file:
            with open(capacity_file, 'r') as f:
                for line in f:
                    if line.startswith("Route:") and "Capacity:" in line:
                        capacity = int(line.split("Capacity:")[1].strip())
                        capacities.append(capacity)
        
        while len(capacities) < 15:
            capacities.append(50)
            
    except Exception as e:
        capacities = [50] * 15
    
    # Create coordinates from locations_with_coords.csv
    coordinates = []
    try:
        import pandas as pd
        coords_df = pd.read_csv('data/locations_with_coords.csv')
        coord_lookup = {row['name']: (row['latitude'], row['longitude']) 
                       for _, row in coords_df.iterrows()}
        
        for location in locations:
            # Try exact match first
            if location in coord_lookup:
                coordinates.append(coord_lookup[location])
            else:
                # Try fuzzy matching
                found = False
                for coord_name, coord in coord_lookup.items():
                    if (location.upper() in coord_name.upper() or 
                        coord_name.upper() in location.upper()):
                        coordinates.append(coord)
                        found = True
                        break
                if not found:
                    # Default coordinates (Hyderabad area)
                    coordinates.append((17.5 + np.random.uniform(-0.2, 0.2), 
                                     78.4 + np.random.uniform(-0.2, 0.2)))
    except:
        # Fallback coordinates
        coordinates = [(17.5 + np.random.uniform(-0.2, 0.2), 
                       78.4 + np.random.uniform(-0.2, 0.2)) 
                      for _ in locations]
    
    print(f"   Final students: {total_students} (target: {TARGET_STUDENTS})")
    print(f"   Depot index: {depot_idx} ({locations[depot_idx]})")
    print(f"   Bus capacities: {capacities[:5]}... (15 total)")
    
    return {
        'stops': locations,
        'stop_to_index': {stop: i for i, stop in enumerate(locations)},
        'demands': demands,
        'depot': depot_idx,
        'num_vehicles': 15,
        'vehicle_capacities': capacities,
        'vehicle_capacity': max(capacities),
        'coordinates': coordinates,
        'total_students': total_students,
        'time_matrix': distance_matrix,  # Pre-computed matrix
        'location_mapping': location_mapping
    }
