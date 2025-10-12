import pandas as pd
import json
from collections import defaultdict

def create_complete_network():
    """Create network with all 156 stops from CSV"""
    
    # Load student data
    df = pd.read_csv('/home/admin-cse/Desktop/Wings_Projects/routers_avanti/bus_optimisation/trash/data_foundation/student_data.csv')
    
    # Count students per stop
    stop_counts = defaultdict(int)
    for _, row in df.iterrows():
        stop_counts[row['halt']] += 1
    
    print(f"Total students: {len(df)}")
    print(f"Unique stops: {len(stop_counts)}")
    
    # Create nodes for all stops
    nodes = []
    
    # Add depot (College Campus)
    nodes.append({
        "node_id": 0,
        "name": "College Campus",
        "student_demand": 0,
        "is_destination": True
    })
    
    # Add all stops from CSV
    node_id = 1
    for stop_name, count in sorted(stop_counts.items()):
        nodes.append({
            "node_id": node_id,
            "name": stop_name,
            "student_demand": count,
            "is_destination": False
        })
        node_id += 1
    
    # Create simple time matrix (all connections = 30 min, depot = 0)
    num_nodes = len(nodes)
    time_matrix = []
    for i in range(num_nodes):
        row = []
        for j in range(num_nodes):
            if i == j:
                row.append(0)
            elif i == 0 or j == 0:  # To/from depot
                row.append(15)  # 15 min to depot
            else:
                row.append(30)  # 30 min between stops
        time_matrix.append(row)
    
    # Create complete network
    complete_network = {
        "network_info": {
            "total_nodes": num_nodes,
            "total_students": len(df),
            "destination": "College Campus",
            "destination_node_id": 0
        },
        "nodes": nodes,
        "time_matrix": time_matrix
    }
    
    # Save complete network
    with open('complete_588_network.json', 'w') as f:
        json.dump(complete_network, f, indent=2)
    
    print(f"✅ Complete network created with {len(df)} students across {len(stop_counts)} stops")
    print(f"This should require all 15 buses!")

if __name__ == "__main__":
    create_complete_network()
