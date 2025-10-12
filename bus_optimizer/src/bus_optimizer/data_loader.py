"""Data loading and processing for bus optimization"""
import json
import pandas as pd
from pathlib import Path

def load_data(data_file_path):
    """Load and process bus route data"""
    with open(data_file_path, 'r') as f:
        data = json.load(f)
    
    # Extract key components
    time_matrix = data['time_matrix']
    stops = data['stops']
    stop_to_index = data['stop_to_index']
    
    # Generate realistic demand (5-25 students per stop, except depot)
    demands = [0] * len(stops)
    depot_idx = stop_to_index.get('COLLEGE CAMPUS', 0)
    
    import random
    random.seed(42)
    for i, stop in enumerate(stops):
        if i != depot_idx:
            demands[i] = random.randint(5, 25)
    
    return {
        'time_matrix': time_matrix,
        'stops': stops,
        'stop_to_index': stop_to_index,
        'demands': demands,
        'depot': depot_idx,
        'num_vehicles': 15,
        'vehicle_capacity': 50
    }
