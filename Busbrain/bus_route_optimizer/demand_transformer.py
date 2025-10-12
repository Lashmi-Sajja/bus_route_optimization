
import json

def transform_demand(base_data):
    """
    Performs the "passenger unit" transformation for split deliveries.
    """
    # --- Extract Base Data ---
    depot_node_name = base_data['network_info']['destination']
    depot_node_info = next((node for node in base_data['nodes'] if node['name'] == depot_node_name), None)
    if depot_node_info is None:
        raise ValueError("Depot node 'College Campus' not found in data.")
    depot_index = depot_node_info['node_id']

    # Ensure depot is at index 0
    nodes = sorted(base_data['nodes'], key=lambda x: x['node_id'] != depot_index)
    
    stop_names = [node['name'] for node in nodes]
    base_demands = [node['student_demand'] for node in nodes]
    base_time_matrix = base_data['time_matrix']
    
    original_ids = [node['node_id'] for node in nodes]
    num_base_nodes = len(nodes)
    
    # Create mapping from original node_id to new index
    id_to_new_index = {original_ids[i]: i for i in range(num_base_nodes)}
    
    mapped_time_matrix = [[0] * num_base_nodes for _ in range(num_base_nodes)]
    for i in range(num_base_nodes):
        for j in range(num_base_nodes):
            # The time matrix rows/cols correspond to the original node order in the JSON
            # We need to map from our sorted order to the original matrix positions
            original_node_i = original_ids[i]
            original_node_j = original_ids[j]
            
            # Find the original positions in the base_data['nodes'] array
            orig_pos_i = next(idx for idx, node in enumerate(base_data['nodes']) if node['node_id'] == original_node_i)
            orig_pos_j = next(idx for idx, node in enumerate(base_data['nodes']) if node['node_id'] == original_node_j)
            
            time = base_time_matrix[orig_pos_i][orig_pos_j]
            mapped_time_matrix[i][j] = int(time) if time != -1 else 1000  # Use 1000 instead of 999999

    # --- Passenger Unit Transformation ---
    data = {}
    data['demands'] = []
    data['node_to_physical_stop'] = []
    data['node_to_stop_name'] = []

    for stop_idx, demand in enumerate(base_demands):
        if demand == 0:
            data['demands'].append(0)
            data['node_to_physical_stop'].append(stop_idx)
            data['node_to_stop_name'].append(stop_names[stop_idx])
        else:
            for _ in range(demand):
                data['demands'].append(1)
                data['node_to_physical_stop'].append(stop_idx)
                data['node_to_stop_name'].append(stop_names[stop_idx])

    # --- Rebuild Time Matrix for Passenger Unit Nodes ---
    num_nodes = len(data['demands'])
    data['time_matrix'] = [[0] * num_nodes for _ in range(num_nodes)]
    for from_node in range(num_nodes):
        for to_node in range(num_nodes):
            from_stop = data['node_to_physical_stop'][from_node]
            to_stop = data['node_to_physical_stop'][to_node]
            data['time_matrix'][from_node][to_node] = mapped_time_matrix[from_stop][to_stop]

    # --- Vehicle and Depot Details ---
    data['num_vehicles'] = 15
    data['vehicle_capacities'] = [50] * 15
    data['depot'] = 0

    print("Demand transformation complete.")
    return data
