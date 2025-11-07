"""
Enhanced demand generator to ensure all 15 buses are used
"""

def generate_high_demand_scenario(stops, stop_to_index):
    """Generate 750+ students to require all 15 buses"""
    
    # Target: 15 buses × 55 students = 825 students minimum
    non_depot_stops = [stop for stop in stops if stop != 'COLLEGE CAMPUS']
    
    demands = [0] * len(stops)
    depot_idx = stop_to_index['COLLEGE CAMPUS']

    base_demand = 825 // len(non_depot_stops)  # ~25 students per stop
    
    for i, stop in enumerate(non_depot_stops):
        # Vary demand: 15-30 students per stop
        variation = (i % 10) + 5  # Add 5-15 variation
        demands[stop_to_index[stop]] = base_demand + variation
    
    # Ensure total >= 825
    total = sum(demands)
    if total < 825:
        # Add remaining to first few stops
        remaining = 825 - total
        for i in range(remaining):
            demands[stop_to_index[non_depot_stops[i]]] += 1
    
    return demands