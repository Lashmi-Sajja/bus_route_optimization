import json
import numpy as np

def fix_time_matrix():
    """Fix constraint violations"""
    
    with open('ortools_time_matrix.json', 'r') as f:
        data = json.load(f)
    
    ortools_data = data['data']
    stop_names = data['stop_names']
    
    # Fix 1: Set correct depot (college campus)
    college_idx = None
    for i, name in enumerate(stop_names):
        if 'college' in name.lower() or 'campus' in name.lower():
            college_idx = i
            break
    
    if college_idx is not None:
        ortools_data['depot'] = college_idx
        print(f"Fixed depot to college at index {college_idx}")
    
    # Fix 2: Increase vehicle capacity or count
    total_students = sum(ortools_data['demands'])
    required_capacity = total_students + 50  # 50 buffer
    
    # Option A: More vehicles
    num_vehicles = max(12, (total_students // 50) + 2)
    ortools_data['num_vehicles'] = num_vehicles
    ortools_data['vehicle_capacities'] = [50] * num_vehicles
    
    print(f"Increased vehicles to {num_vehicles} (capacity: {num_vehicles * 50})")
    
    # Fix 3: Handle unreachable nodes with estimated times
    matrix = ortools_data['time_matrix']
    n = len(matrix)
    
    # Replace 9999 with estimated travel times based on average
    reachable_times = []
    for i in range(n):
        for j in range(n):
            if i != j and matrix[i][j] < 9999:
                reachable_times.append(matrix[i][j])
    
    if reachable_times:
        avg_time = sum(reachable_times) / len(reachable_times)
        max_reasonable_time = avg_time * 3  # 3x average as max
        
        for i in range(n):
            for j in range(n):
                if i != j and matrix[i][j] >= 9999:
                    matrix[i][j] = max_reasonable_time
        
        print(f"Fixed unreachable nodes with {max_reasonable_time:.1f} min travel time")
    
    # Save fixed data
    with open('ortools_time_matrix_fixed.json', 'w') as f:
        json.dump({
            'data': ortools_data,
            'stop_names': stop_names
        }, f, indent=2)
    
    return ortools_data

if __name__ == "__main__":
    fixed_data = fix_time_matrix()
    
    # Verify fixes
    total_demand = sum(fixed_data['demands'])
    total_capacity = sum(fixed_data['vehicle_capacities'])
    
    print(f"\n=== FIXES APPLIED ===")
    print(f"Students: {total_demand}")
    print(f"Total capacity: {total_capacity}")
    print(f"Capacity sufficient: {total_capacity >= total_demand}")
    print(f"Depot at college: {fixed_data['depot']}")
    print(f"Vehicles: {fixed_data['num_vehicles']}")
