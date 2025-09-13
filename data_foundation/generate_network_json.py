
import pandas as pd
import numpy as np
import json
import math

def generate_network_files():
    """
    Generates two JSON files representing the bus network:
    1. network_adjacency_list.json: An adjacency list with travel times.
    2. unified_bus_network.json: A comprehensive file with node details,
       student demand, and a travel time matrix.
    """
    # --- Configuration ---
    base_path = "/home/aps/bus_optimisation/data_foundation/"
    locations_file = base_path + "locations_with_coords.csv"
    pairs_file = base_path + "filtered_pairs.csv"
    student_data_file = base_path + "student_data.csv"
    adj_list_output_file = base_path + "network_adjacency_list.json"
    unified_output_file = base_path + "unified_bus_network.json"
    destination_name = "College Campus"

    # --- Load Data ---
    try:
        locations_df = pd.read_csv(locations_file)
        pairs_df = pd.read_csv(pairs_file)
        student_df = pd.read_csv(student_data_file)
    except FileNotFoundError as e:
        print(f"Error: Could not find input file. {e}")
        return

    print("Data loaded successfully.")

    # --- Calculate Student Demand ---
    # The strip() is important to remove leading/trailing whitespace
    student_demand = student_df['halt'].str.strip().value_counts().to_dict()

    # --- Travel Time Calculation Logic (from React component) ---
    def calculate_distance(lat1, lng1, lat2, lng2):
        R = 6371  # Earth's radius in km
        dLat = math.radians(lat2 - lat1)
        dLng = math.radians(lng2 - lng1)
        a = (math.sin(dLat / 2) * math.sin(dLat / 2) +
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * 
             math.sin(dLng / 2) * math.sin(dLng / 2))
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c

    def calculate_bus_time(distance):
        base_time = (distance / 18) * 60
        stop_time = distance * 1
        total_time = max(base_time + stop_time, 5)
        return round(total_time)

    # --- Generate network_adjacency_list.json ---
    print("Generating network_adjacency_list.json...")
    adjacency_list = {}
    id_to_loc = locations_df.set_index('id').to_dict('index')

    for _, row in pairs_df.iterrows():
        id1, id2 = row['node1_id'], row['node2_id']
        loc1 = id_to_loc[id1]
        loc2 = id_to_loc[id2]

        distance = calculate_distance(loc1['latitude'], loc1['longitude'], loc2['latitude'], loc2['longitude'])
        time = calculate_bus_time(distance)

        # Add forward connection
        if id1 not in adjacency_list:
            adjacency_list[id1] = []
        adjacency_list[id1].append({
            "destination": id2,
            "destination_name": loc2['name'],
            "travel_time": time
        })

        # Add backward connection
        if id2 not in adjacency_list:
            adjacency_list[id2] = []
        adjacency_list[id2].append({
            "destination": id1,
            "destination_name": loc1['name'],
            "travel_time": time
        })

    with open(adj_list_output_file, 'w') as f:
        json.dump(adjacency_list, f, indent=2)
    print(f"Successfully created {adj_list_output_file}")

    # --- Generate unified_bus_network.json ---
    print("Generating unified_bus_network.json...")
    
    # 1. Network Info
    destination_node = locations_df[locations_df['name'] == destination_name]
    destination_id = destination_node.iloc[0]['id'] if not destination_node.empty else -1

    network_info = {
        "total_nodes": len(locations_df),
        "total_students": len(student_df),
        "destination": destination_name,
        "destination_node_id": int(destination_id)
    }

    # 2. Nodes List
    nodes_list = []
    for _, row in locations_df.iterrows():
        node_name = row['name'].strip()
        nodes_list.append({
            "node_id": row['id'],
            "name": node_name,
            "student_demand": student_demand.get(node_name, 0),
            "is_destination": node_name == destination_name
        })

    # 3. Time Matrix
    num_nodes = len(locations_df)
    id_to_idx = {node_id: i for i, node_id in enumerate(locations_df['id'])}
    time_matrix = [[-1] * num_nodes for _ in range(num_nodes)]

    for i in range(num_nodes):
        time_matrix[i][i] = 0

    for _, row in pairs_df.iterrows():
        id1, id2 = row['node1_id'], row['node2_id']
        idx1 = id_to_idx[id1]
        idx2 = id_to_idx[id2]
        
        loc1 = id_to_loc[id1]
        loc2 = id_to_loc[id2]
        distance = calculate_distance(loc1['latitude'], loc1['longitude'], loc2['latitude'], loc2['longitude'])
        time = calculate_bus_time(distance)
        
        time_matrix[idx1][idx2] = time
        time_matrix[idx2][idx1] = time

    unified_network = {
        "network_info": network_info,
        "nodes": nodes_list,
        "time_matrix": time_matrix
    }

    with open(unified_output_file, 'w') as f:
        json.dump(unified_network, f, indent=2)
    print(f"Successfully created {unified_output_file}")

if __name__ == "__main__":
    generate_network_files()
