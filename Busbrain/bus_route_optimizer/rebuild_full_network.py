import json
import pandas as pd
from collections import defaultdict

def rebuild_full_network():
    """Rebuild the network with full 588 students from student_data.csv"""
    
    # Load the current network structure
    with open('/home/admin-cse/Desktop/Wings_Projects/routers_avanti/bus_optimisation/trash/data_foundation/unified_bus_network.json', 'r') as f:
        network = json.load(f)
    
    # Load the full student data
    student_df = pd.read_csv('/home/admin-cse/Desktop/Wings_Projects/routers_avanti/bus_optimisation/trash/data_foundation/student_data.csv')
    
    # Count students per halt (stop)
    halt_counts = defaultdict(int)
    for _, row in student_df.iterrows():
        halt = row['halt']
        halt_counts[halt] += 1
    
    print(f"Total students in CSV: {len(student_df)}")
    print(f"Unique halts: {len(halt_counts)}")
    
    # Update node demands based on actual student counts
    updated_nodes = []
    total_students = 0
    
    for node in network['nodes']:
        node_name = node['name']
        
        # Find matching halt in student data
        actual_demand = halt_counts.get(node_name, 0)
        
        updated_node = node.copy()
        updated_node['student_demand'] = actual_demand
        updated_nodes.append(updated_node)
        
        total_students += actual_demand
        
        if actual_demand > 0:
            print(f"{node_name}: {actual_demand} students")
    
    # Update network info
    network['nodes'] = updated_nodes
    network['network_info']['total_students'] = total_students
    
    # Save the updated network
    with open('full_unified_bus_network.json', 'w') as f:
        json.dump(network, f, indent=2)
    
    print(f"\n✅ Updated network saved with {total_students} students")
    print(f"File: full_unified_bus_network.json")
    
    return network

if __name__ == "__main__":
    rebuild_full_network()
