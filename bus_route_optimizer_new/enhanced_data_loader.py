"""Enhanced data loader that forces all 157 coordinates to be loaded"""
import pandas as pd
import numpy as np
from pathlib import Path

def load_all_coordinates_data():
    """Load ALL 157 coordinates regardless of existing student data"""
    print("📊 Loading ALL coordinates data (force mode)...")
    
    # Load all coordinates
    coords_df = pd.read_csv('locations_with_coords.csv')
    print(f"   Total coordinates available: {len(coords_df)}")
    
    # Use ALL coordinate locations as stops
    all_stops = coords_df['name'].tolist()
    
    # Add BVRITH depot at beginning if not present
    if 'BVRITH' not in all_stops:
        all_stops.insert(0, 'BVRITH')
        # Add BVRITH coordinates (Bachupally)
        bvrith_row = pd.DataFrame({
            'name': ['BVRITH'],
            'latitude': [17.5543],
            'longitude': [78.3635]
        })
        coords_df = pd.concat([bvrith_row, coords_df], ignore_index=True)
    
    # Create stop to index mapping
    stop_to_index = {stop: i for i, stop in enumerate(all_stops)}
    depot_idx = stop_to_index['BVRITH']
    
    # Load existing student demand where available
    try:
        base_path = Path(__file__).parent
        student_file = base_path / "student_data.csv"
        
        student_demand = {}
        if student_file.exists():
            with open(student_file, 'r') as f:
                next(f)  # Skip header
                for line in f:
                    parts = line.strip().split(',')
                    if len(parts) >= 5:
                        halt = parts[4].strip('"')
                        # Handle compound names
                        primary_halt = halt.split(',')[0].strip()
                        student_demand[primary_halt] = student_demand.get(primary_halt, 0) + 1
        
        print(f"   Student demand loaded for {len(student_demand)} stops")
    except Exception as e:
        print(f"   Warning: Could not load student data: {e}")
        student_demand = {}
    
    # Assign demands to all stops - LIMIT TO 588 TOTAL
    demands = [0] * len(all_stops)
    total_students = 0
    TARGET_STUDENTS = 588
    
    # First pass: assign known student demands
    known_demand_total = 0
    for i, stop in enumerate(all_stops):
        if i != depot_idx and stop in student_demand:
            demands[i] = student_demand[stop]
            known_demand_total += demands[i]
    
    print(f"   Known student demand: {known_demand_total} students")
    
    # Second pass: distribute remaining students to stops without data
    remaining_students = TARGET_STUDENTS - known_demand_total
    stops_without_demand = [i for i, stop in enumerate(all_stops) 
                           if i != depot_idx and stop not in student_demand]
    
    if remaining_students > 0 and stops_without_demand:
        # Distribute remaining students evenly
        students_per_stop = max(1, remaining_students // len(stops_without_demand))
        extra_students = remaining_students % len(stops_without_demand)
        
        np.random.seed(42)  # Deterministic
        for i, stop_idx in enumerate(stops_without_demand):
            base_demand = students_per_stop
            if i < extra_students:
                base_demand += 1
            demands[stop_idx] = base_demand
    
    # Calculate actual total
    total_students = sum(demands)
    
    # Adjust if we exceed 588
    if total_students > TARGET_STUDENTS:
        excess = total_students - TARGET_STUDENTS
        # Remove excess from stops with assigned (non-real) demand
        for i in reversed(stops_without_demand):
            if excess <= 0:
                break
            reduction = min(demands[i], excess)
            demands[i] -= reduction
            excess -= reduction
        total_students = sum(demands)
    
    print(f"   Final student total: {total_students} (target: {TARGET_STUDENTS})")
    print(f"   Total stops: {len(all_stops)} (including depot)")
    
    # Load or create bus capacities
    try:
        base_path = Path(__file__).parent
        capacity_file = base_path / "routeCapacityDistribution"
        
        capacities = []
        if capacity_file.exists():
            with open(capacity_file, 'r') as f:
                for line in f:
                    if line.startswith("Route:") and "Capacity:" in line:
                        capacity = int(line.split("Capacity:")[1].strip())
                        capacities.append(capacity)
        
        # Ensure we have 15 bus capacities
        while len(capacities) < 15:
            capacities.append(50)  # Default 50 students per bus
            
        print(f"   Bus capacities: {capacities[:5]}... (15 total)")
    except Exception as e:
        print(f"   Warning: Could not load capacity data: {e}")
        capacities = [50] * 15  # Default all buses to 50 capacity
    
    # Create coordinates array matching stop order
    coordinates = []
    for stop in all_stops:
        if stop == 'BVRITH':
            coordinates.append((17.5543, 78.3635))  # Bachupally coordinates
        else:
            # Find coordinates for this stop
            coord_row = coords_df[coords_df['name'] == stop]
            if not coord_row.empty:
                coordinates.append((coord_row.iloc[0]['latitude'], coord_row.iloc[0]['longitude']))
            else:
                # Fallback coordinates (should not happen)
                coordinates.append((17.5, 78.4))
    
    return {
        'stops': all_stops,
        'stop_to_index': stop_to_index,
        'demands': demands,
        'depot': depot_idx,
        'num_vehicles': 15,
        'vehicle_capacities': capacities,
        'vehicle_capacity': max(capacities),
        'coordinates': coordinates,
        'total_students': total_students,
        'target_students': TARGET_STUDENTS
    }
