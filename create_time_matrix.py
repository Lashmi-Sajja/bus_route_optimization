import json
import numpy as np

def create_time_matrix_from_adjacency():
    """Convert adjacency list to full time matrix"""
    
    # Load network data
    with open('data_foundation/network_adjacency_list.json', 'r') as f:
        adjacency = json.load(f)
    
    with open('unified_bus_network.json', 'r') as f:
        network = json.load(f)
    
    # Get all nodes and create mapping
    nodes = network['nodes']
    node_map = {node['node_id']: i for i, node in enumerate(nodes)}
    num_nodes = len(nodes)
    
    # Initialize matrix
    time_matrix = np.full((num_nodes, num_nodes), 9999)
    np.fill_diagonal(time_matrix, 0)
    
    # Fill direct connections
    for node_id, connections in adjacency.items():
        node_id = int(node_id)
        if node_id in node_map:
            from_idx = node_map[node_id]
            for conn in connections:
                dest_id = conn['destination']
                if dest_id in node_map:
                    to_idx = node_map[dest_id]
                    time_matrix[from_idx][to_idx] = conn['travel_time']
    
    # Floyd-Warshall for shortest paths
    for k in range(num_nodes):
        for i in range(num_nodes):
            for j in range(num_nodes):
                if time_matrix[i][k] + time_matrix[k][j] < time_matrix[i][j]:
                    time_matrix[i][j] = time_matrix[i][k] + time_matrix[k][j]
    
    return time_matrix.tolist(), [node['name'] for node in nodes]

def create_ortools_data(time_matrix, demands, num_vehicles=5, vehicle_capacity=50):
    """Create OR-Tools compatible data structure"""
    
    # Add depot (college) at index 0 if not already there
    depot = 0
    
    data = {
        'time_matrix': time_matrix,
        'demands': demands,
        'vehicle_capacities': [vehicle_capacity] * num_vehicles,
        'num_vehicles': num_vehicles,
        'depot': depot
    }
    
    return data

if __name__ == "__main__":
    # Create time matrix
    time_matrix, stop_names = create_time_matrix_from_adjacency()
    
    # Get demands
    with open('unified_bus_network.json', 'r') as f:
        network = json.load(f)
    
    demands = [node['student_demand'] for node in network['nodes']]
    
    # Create OR-Tools data
    ortools_data = create_ortools_data(time_matrix, demands)
    
    print(f"Matrix size: {len(time_matrix)}x{len(time_matrix)}")
    print(f"Total students: {sum(demands)}")
    print(f"Vehicles: {ortools_data['num_vehicles']}")
    print(f"Vehicle capacity: {ortools_data['vehicle_capacities'][0]}")
    
    # Save for OR-Tools
    with open('ortools_time_matrix.json', 'w') as f:
        json.dump({
            'data': ortools_data,
            'stop_names': stop_names
        }, f, indent=2)
