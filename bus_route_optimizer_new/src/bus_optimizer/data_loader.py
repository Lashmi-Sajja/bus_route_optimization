"""Data loading and processing for bus optimization"""
import json
from pathlib import Path

def load_student_demand(student_file_path="student_data.csv"):
    """Load actual student demand per stop from specified CSV file"""
    base_path = Path(__file__).parent.parent.parent / "data"
    student_file = base_path / student_file_path
    
    # Load all unique stops and normalize them
    base_path = Path(__file__).parent.parent.parent / "data"
    stops_file = base_path / "uniqueStopNames"
    with open(stops_file, 'r') as f:
        valid_stops = set()
        for line in f:
            stop = line.strip().strip('"')
            if stop:
                valid_stops.add(stop)
    
    demand_by_stop = {}
    
    with open(student_file, 'r') as f:
        next(f)  # Skip header
        for line in f:
            parts = line.strip().split(',')
            if len(parts) >= 5:
                halt = parts[4].strip().strip('"')  # Get halt column (index 4)
                
                # Try exact match first
                if halt in valid_stops:
                    demand_by_stop[halt] = demand_by_stop.get(halt, 0) + 1
                else:
                    # Handle compound names - take first part
                    primary_halt = halt.split(',')[0].strip()
                    if primary_halt in valid_stops:
                        demand_by_stop[primary_halt] = demand_by_stop.get(primary_halt, 0) + 1
    
    return demand_by_stop

def load_stops_and_capacities():
    """Load actual stop names and route capacities from BRO data"""
    base_path = Path(__file__).parent.parent.parent / "data"
    
    # Load unique stop names
    stops_file = base_path / "uniqueStopNames"
    with open(stops_file, 'r') as f:
        stops = [line.strip().strip('"') for line in f if line.strip()]
    
    # Add BVRITH depot at beginning and terminus stops for each route
    stops.insert(0, "BVRITH")
    for i in range(1, 16):  # Add 15 terminus stops for 15 routes
        stops.append(f"TERMINUS_{i}")
    
    # Load route capacities
    capacity_file = base_path / "routeCapacityDistribution"
    capacities = []
    with open(capacity_file, 'r') as f:
        for line in f:
            if line.startswith("Route:") and "Capacity:" in line:
                capacity = int(line.split("Capacity:")[1].strip())
                capacities.append(capacity)
    
    return stops, capacities

def load_data(student_file_path="student_data.csv"):
    """Load and process bus route data"""
    stops, capacities = load_stops_and_capacities()
    student_demand = load_student_demand(student_file_path)
    
    # Create stop to index mapping
    stop_to_index = {stop: i for i, stop in enumerate(stops)}
    
    # BVRITH is always at index 0 (depot)
    depot_idx = 0
    
    # Map actual student demands to stops
    demands = [0] * len(stops)
    total_students = 0
    for i, stop in enumerate(stops):
        if i != depot_idx and not stop.startswith("TERMINUS_"):
            demand = student_demand.get(stop, 0)
            demands[i] = demand
            total_students += demand
    
    print(f"Total students loaded: {total_students}")
    print(f"Total stops: {len(stops)} (including BVRITH depot + 15 terminus)")
    
    # Create simple time matrix (distance-based approximation)
    import random
    random.seed(42)
    time_matrix = [[0 for _ in range(len(stops))] for _ in range(len(stops))]
    for i in range(len(stops)):
        for j in range(len(stops)):
            if i != j:
                time_matrix[i][j] = random.randint(10, 60)  # 10-60 minutes
    
    return {
        'time_matrix': time_matrix,
        'stops': stops,
        'stop_to_index': stop_to_index,
        'demands': demands,
        'depot': depot_idx,
        'num_vehicles': len(capacities),
        'vehicle_capacities': capacities,
        'vehicle_capacity': max(capacities)  # For backward compatibility
    }
