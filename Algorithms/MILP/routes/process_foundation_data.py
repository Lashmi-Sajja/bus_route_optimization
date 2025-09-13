#!/usr/bin/env python3
"""
Process foundation data for evening bus drop-off optimization using MILP.
Converts student_data.csv and network data into MILP-compatible format.
"""

import pandas as pd
import json
import numpy as np
import os

def load_foundation_data():
    """Load all foundation data files."""
    base_path = "data_foundation"
    
    # Load student data
    students_df = pd.read_csv(f"{base_path}/student_data.csv")
    
    # Load network data
    with open(f"{base_path}/unified_bus_network.json", 'r') as f:
        network_data = json.load(f)
    
    with open(f"{base_path}/network_adjacency_list.json", 'r') as f:
        adjacency_data = json.load(f)
    
    # Load locations
    locations_df = pd.read_csv(f"{base_path}/locations.csv")
    
    return students_df, network_data, adjacency_data, locations_df

def create_stops_data(students_df, network_data):
    """Create stops.csv with student demand per stop and evening time windows."""
    
    # Count students per halt (stop)
    student_counts = students_df['halt'].value_counts().to_dict()
    
    # Create stops dataframe
    stops_data = []
    
    # Add College Campus as depot (0 demand for drop-off, early time window)
    stops_data.append({
        'stop_name': 'College Campus',
        'student_demand': 0,
        'earliest_arrival': 300,  # 5:00 PM (17:00) in minutes from midnight
        'latest_arrival': 330     # 5:30 PM (17:30) - buses start leaving
    })
    
    # Evening drop-off time windows (5:30 PM to 8:00 PM)
    base_earliest = 330  # 5:30 PM
    base_latest = 480    # 8:00 PM
    
    # Add all stops with student demand and time windows
    for stop_name, count in student_counts.items():
        if stop_name != 'College Campus':  # Avoid duplicate
            stops_data.append({
                'stop_name': stop_name,
                'student_demand': count,
                'earliest_arrival': base_earliest,
                'latest_arrival': base_latest
            })
    
    stops_df = pd.DataFrame(stops_data)
    return stops_df

def create_time_matrix(stops_df, adjacency_data, network_data):
    """Create time matrix using shortest path between all stops."""
    
    # Create node name to ID mapping from network data
    node_map = {}
    for node in network_data['nodes']:
        node_map[node['name']] = node['node_id']
    
    stop_names = stops_df['stop_name'].tolist()
    n_stops = len(stop_names)
    
    # Initialize with large values (INF)
    time_matrix = np.full((n_stops, n_stops), 9999)
    
    # Set diagonal to 0
    np.fill_diagonal(time_matrix, 0)
    
    # Fill direct connections from adjacency data
    for i, stop1 in enumerate(stop_names):
        if stop1 in node_map:
            node1_id = str(node_map[stop1])
            if node1_id in adjacency_data:
                for connection in adjacency_data[node1_id]:
                    dest_name = connection['destination_name']
                    if dest_name in stop_names:
                        j = stop_names.index(dest_name)
                        time_matrix[i][j] = connection['travel_time']
    
    # Apply Floyd-Warshall for shortest paths
    for k in range(n_stops):
        for i in range(n_stops):
            for j in range(n_stops):
                if time_matrix[i][k] + time_matrix[k][j] < time_matrix[i][j]:
                    time_matrix[i][j] = time_matrix[i][k] + time_matrix[k][j]
    
    # Create DataFrame
    time_df = pd.DataFrame(time_matrix, index=stop_names, columns=stop_names)
    return time_df

def create_buses_data(students_df):
    """Create buses.csv with appropriate capacity."""
    total_students = len(students_df)
    
    # Estimate number of buses needed (assuming 40 capacity per bus)
    bus_capacity = 40
    num_buses = max(3, (total_students + bus_capacity - 1) // bus_capacity)
    
    buses_data = []
    for i in range(num_buses):
        buses_data.append({
            'bus_id': i,
            'capacity': bus_capacity
        })
    
    buses_df = pd.DataFrame(buses_data)
    return buses_df

def save_milp_data(stops_df, time_df, buses_df):
    """Save processed data to MILP input directory."""
    output_dir = "Algorithms/MILP/data/input"
    os.makedirs(output_dir, exist_ok=True)
    
    # Save files
    stops_df.to_csv(f"{output_dir}/stops.csv", index=False)
    time_df.to_csv(f"{output_dir}/time_matrix.csv")
    buses_df.to_csv(f"{output_dir}/buses.csv", index=False)
    
    print(f"Data saved to {output_dir}/")
    print(f"- Stops: {len(stops_df)} stops")
    print(f"- Buses: {len(buses_df)} buses")
    print(f"- Total students: {stops_df['student_demand'].sum()}")

def main():
    """Main processing function."""
    print("Processing foundation data for evening drop-off optimization...")
    
    # Load foundation data
    students_df, network_data, adjacency_data, locations_df = load_foundation_data()
    
    # Create MILP input data
    stops_df = create_stops_data(students_df, network_data)
    time_df = create_time_matrix(stops_df, adjacency_data, network_data)
    buses_df = create_buses_data(students_df)
    
    # Save processed data
    save_milp_data(stops_df, time_df, buses_df)
    
    print("\nData processing complete!")
    print("You can now run the MILP solver with: python Algorithms/MILP/src/main_solver.py")

if __name__ == "__main__":
    main()
