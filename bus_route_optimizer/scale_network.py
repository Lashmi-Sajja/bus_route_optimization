import json

def scale_network_to_588():
    """Scale the current network to have ~588 students"""
    
    # Load current network
    with open('/home/admin-cse/Desktop/Wings_Projects/routers_avanti/bus_optimisation/trash/data_foundation/unified_bus_network.json', 'r') as f:
        network = json.load(f)
    
    # Current total: 266, target: 588
    scale_factor = 588 / 266
    
    total_students = 0
    for node in network['nodes']:
        if node['student_demand'] > 0:
            # Scale up the demand
            original_demand = node['student_demand']
            scaled_demand = max(1, int(original_demand * scale_factor))
            node['student_demand'] = scaled_demand
            total_students += scaled_demand
            print(f"{node['name']}: {original_demand} -> {scaled_demand}")
    
    # Update network info
    network['network_info']['total_students'] = total_students
    
    # Save scaled network
    with open('scaled_unified_bus_network.json', 'w') as f:
        json.dump(network, f, indent=2)
    
    print(f"\n✅ Scaled network saved with {total_students} students")
    print(f"This should require ~{total_students//50 + 1} buses")

if __name__ == "__main__":
    scale_network_to_588()
