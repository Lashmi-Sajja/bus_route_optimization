import json

def fix_reverse_routing():
    """Fix matrix for college pickup -> home delivery routing"""
    
    with open('ortools_time_matrix_fixed.json', 'r') as f:
        data = json.load(f)
    
    ortools_data = data['data']
    stop_names = data['stop_names']
    
    # Find college index
    college_idx = None
    for i, name in enumerate(stop_names):
        if 'college' in name.lower() or 'campus' in name.lower():
            college_idx = i
            break
    
    # Fix 1: Set depot back to index 0 (bus parking/start point)
    ortools_data['depot'] = 0
    
    # Fix 2: Reverse the demand logic
    # College has all students (pickup point), other stops have 0 demand initially
    original_demands = ortools_data['demands'].copy()
    
    # Set college as pickup point with total students
    total_students = sum(original_demands)
    new_demands = [0] * len(original_demands)
    
    if college_idx is not None:
        new_demands[college_idx] = -total_students  # Negative = pickup
        
        # Set delivery demands at home stops (positive = delivery)
        for i, demand in enumerate(original_demands):
            if i != college_idx and demand > 0:
                new_demands[i] = demand
    
    ortools_data['demands'] = new_demands
    
    # Save corrected data
    with open('ortools_reverse_routing.json', 'w') as f:
        json.dump({
            'data': ortools_data,
            'stop_names': stop_names,
            'college_index': college_idx
        }, f, indent=2)
    
    print(f"Fixed reverse routing:")
    print(f"- Depot: Index {ortools_data['depot']} ({stop_names[0]})")
    print(f"- College pickup: Index {college_idx} ({stop_names[college_idx] if college_idx else 'Not found'})")
    print(f"- Total pickup: {-new_demands[college_idx] if college_idx else 0} students")
    print(f"- Delivery stops: {sum(1 for d in new_demands if d > 0)}")
    
    return ortools_data

if __name__ == "__main__":
    fix_reverse_routing()
