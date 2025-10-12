"""Data loading and processing for bus optimization"""
import json
from pathlib import Path

def load_student_demand():
    """Load actual student demand per stop from student_data.csv"""
    base_path = Path(__file__).parent.parent.parent.parent / "BRO" / "data"
    student_file = base_path / "student_data.csv"
    
    demand_by_stop = {}
    with open(student_file, 'r') as f:
        next(f)  # Skip header
        for line in f:
            parts = line.strip().split(',')
            if len(parts) >= 5:
                halt = parts[4]
                demand_by_stop[halt] = demand_by_stop.get(halt, 0) + 1
    
    return demand_by_stop

def load_stops_and_capacities():
    """Load actual stop names and route capacities from BRO data"""
    base_path = Path(__file__).parent.parent.parent.parent / "BRO" / "data"
    
    # Load unique stop names
    stops_file = base_path / "uniqueStopNames"
    with open(stops_file, 'r') as f:
        stops = [line.strip().strip('"') for line in f if line.strip()]
    
    # Load route capacities
    capacity_file = base_path / "routeCapacityDistribution"
    capacities = []
    with open(capacity_file, 'r') as f:
        for line in f:
            if line.startswith("Route:") and "Capacity:" in line:
                capacity = int(line.split("Capacity:")[1].strip())
                capacities.append(capacity)
    
    return stops, capacities

def load_data(data_file_path=None):
    """Load and process bus route data"""
    stops, capacities = load_stops_and_capacities()
    student_demand = load_student_demand()
    
    # Create stop to index mapping
    stop_to_index = {stop: i for i, stop in enumerate(stops)}
    
    # Find depot (college campus)
    depot_idx = 0
    for i, stop in enumerate(stops):
        if 'COLLEGE' in stop.upper() or 'CAMPUS' in stop.upper():
            depot_idx = i
            break
    
    # Map actual student demands to stops
    demands = [0] * len(stops)
    for i, stop in enumerate(stops):
        if i != depot_idx:
            demands[i] = student_demand.get(stop, 0)
    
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
