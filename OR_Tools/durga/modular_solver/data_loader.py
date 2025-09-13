"""
Data loader module to connect CSV files to the routing solver.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any

def load_routing_data(data_dir: str = "data") -> Dict[str, Any]:
    """Load all required data from CSV files."""
    
    # Load datasets
    students_df = pd.read_csv(f"{data_dir}/student_data.csv")
    locations_df = pd.read_csv(f"{data_dir}/locations_with_coords.csv")
    edges_df = pd.read_csv(f"{data_dir}/filtered_edge_costs.csv")
    
    # Create location name to ID mapping
    location_map = {name: idx for idx, name in enumerate(locations_df['name'])}
    
    # Create sparse distance matrix
    num_locations = len(locations_df)
    distance_matrix = np.full((num_locations, num_locations), 999999, dtype=int)
    np.fill_diagonal(distance_matrix, 0)
    
    # Fill from edge costs using node IDs
    for _, row in edges_df.iterrows():
        from_id = int(row['node1_id']) - 1  # Convert to 0-based
        to_id = int(row['node2_id']) - 1
        cost = int(row['distance_km'] * 1000)  # Convert to meters
        
        if 0 <= from_id < num_locations and 0 <= to_id < num_locations:
            distance_matrix[from_id][to_id] = cost
            distance_matrix[to_id][from_id] = cost  # Symmetric
    
    # Create demands from student halt locations
    demands = [0] * num_locations
    halt_counts = students_df['halt'].value_counts()
    
    for halt_name, count in halt_counts.items():
        if halt_name in location_map:
            location_idx = location_map[halt_name]
            demands[location_idx] = count
    
    # Vehicle setup (50 students per bus)
    total_students = sum(demands)
    num_vehicles = max(1, (total_students + 49) // 50)
    vehicle_capacities = [50] * num_vehicles
    
    return {
        'distance_matrix': distance_matrix.tolist(),
        'demands': demands,
        'vehicle_capacities': vehicle_capacities,
        'num_vehicles': num_vehicles,
        'locations': locations_df.to_dict('records'),
        'depot': 0  # First location as depot
    }
