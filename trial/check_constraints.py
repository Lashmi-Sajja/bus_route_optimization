import json

def check_constraints():
    """Check if time matrix satisfies OR-Tools constraints"""
    
    with open('ortools_time_matrix.json', 'r') as f:
        data = json.load(f)
    
    ortools_data = data['data']
    stop_names = data['stop_names']
    
    # Basic constraint checks
    matrix = ortools_data['time_matrix']
    demands = ortools_data['demands']
    capacities = ortools_data['vehicle_capacities']
    
    print("=== CONSTRAINT ANALYSIS ===")
    
    # 1. Matrix symmetry and validity
    n = len(matrix)
    print(f"Matrix size: {n}x{n}")
    print(f"Diagonal zeros: {all(matrix[i][i] == 0 for i in range(n))}")
    
    # 2. Capacity vs Demand
    total_demand = sum(demands)
    total_capacity = sum(capacities)
    print(f"Total students: {total_demand}")
    print(f"Total capacity: {total_capacity}")
    print(f"Capacity sufficient: {total_capacity >= total_demand}")
    
    # 3. Unreachable nodes
    unreachable = 0
    for i in range(n):
        for j in range(n):
            if i != j and matrix[i][j] >= 9999:
                unreachable += 1
    
    print(f"Unreachable pairs: {unreachable}/{n*n}")
    
    # 4. Depot accessibility
    depot = ortools_data['depot']
    depot_reachable = sum(1 for i in range(n) if matrix[depot][i] < 9999)
    print(f"Depot can reach: {depot_reachable}/{n} stops")
    
    # 5. Triangle inequality violations
    violations = 0
    for i in range(min(10, n)):  # Check first 10 for speed
        for j in range(min(10, n)):
            for k in range(min(10, n)):
                if matrix[i][j] + matrix[j][k] < matrix[i][k] - 1:  # Allow 1 min tolerance
                    violations += 1
    
    print(f"Triangle inequality violations (sample): {violations}")
    
    # 6. Check if college is destination
    college_idx = None
    for i, name in enumerate(stop_names):
        if 'college' in name.lower() or 'campus' in name.lower():
            college_idx = i
            break
    
    if college_idx is not None:
        print(f"College found at index {college_idx}: {stop_names[college_idx]}")
        print(f"Depot matches college: {depot == college_idx}")
    
    return {
        'capacity_ok': total_capacity >= total_demand,
        'matrix_valid': unreachable < n*n * 0.1,  # Less than 10% unreachable
        'depot_connected': depot_reachable > n * 0.8  # Depot reaches 80%+ stops
    }

if __name__ == "__main__":
    results = check_constraints()
    print(f"\n=== CONSTRAINT SATISFACTION ===")
    for constraint, satisfied in results.items():
        status = "✓ PASS" if satisfied else "✗ FAIL"
        print(f"{constraint}: {status}")
