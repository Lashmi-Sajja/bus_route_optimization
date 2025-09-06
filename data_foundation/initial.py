import json
import random
import numpy as np
from collections import defaultdict

# Set seed for reproducible results
random.seed(42)
np.random.seed(42)

# All unique stops from the 3 routes
all_stops = [
    # Route 1 stops
    "Uppal Depot", "Peerzadiguda", "Uppal Ring Road", "Ramanthapur", "Nallakunta", 
    "Six Number Junction", "Shivam Road", "Vidhyanagar", "Ramnagar", "RTC X Road", 
    "Narayanaguda", "Himayath Nagar", "Liberty", "Khairatabad X Road", "Punjagutta", 
    "Ameerpet", "Mytrivanam / SR Nagar", "SR Nagar", "ESI", "Erragadda", "Bharath Nagar", 
    "Moosapet signal", "Kukatpally", "VV Nagar", "JNTU", "Nizampet X Road",
    
    # Route 2 stops (some overlap with Route 1)
    "Kalyan Nagar", "Rajiv Nagar", "Borabanda", "Moti Nagar", "KPHB Road No.1", 
    "KPHB Temple Bus-stop",
    
    # Route 3 stops
    "SAGAR X ROAD", "L. B. Nagar", "LB Nagar X Road", "Astalaxmi Arch", "Dilsukhnagar", 
    "Kothapet X Road", "Musharambagh", "Nalgonda X Road", "King Koti X Road", 
    "Greenland Hotel", "Balkampet", "Sanath Nagar", "Sanath Nagar – Challa Apartments",
    
    # Common destination
    "College Campus"
]

# Remove duplicates while preserving order
unique_stops = []
seen = set()
for stop in all_stops:
    if stop not in seen:
        unique_stops.append(stop)
        seen.add(stop)

print(f"Total unique stops: {len(unique_stops)}")

# Create node mapping
node_mapping = {stop: i for i, stop in enumerate(unique_stops)}
num_nodes = len(unique_stops)

# Initialize adjacency matrix with infinity (no direct connection)
INF = float('inf')
time_matrix = [[INF for _ in range(num_nodes)] for _ in range(num_nodes)]

# Set diagonal to 0 (same location)
for i in range(num_nodes):
    time_matrix[i][i] = 0

def add_route_connections(route_stops, route_times):
    """Add connections for a sequential route"""
    for i in range(len(route_stops) - 1):
        current_stop = route_stops[i]
        next_stop = route_stops[i + 1]
        
        if current_stop in node_mapping and next_stop in node_mapping:
            current_idx = node_mapping[current_stop]
            next_idx = node_mapping[next_stop]
            
            # Calculate time difference (convert time strings to minutes)
            current_time = route_times[i]
            next_time = route_times[i + 1]
            
            time_diff = calculate_time_diff(current_time, next_time)
            
            # Add bidirectional connection
            time_matrix[current_idx][next_idx] = time_diff
            time_matrix[next_idx][current_idx] = time_diff

def calculate_time_diff(time1, time2):
    """Calculate time difference in minutes"""
    def time_to_minutes(time_str):
        hours, minutes = map(int, time_str.split(':'))
        return hours * 60 + minutes
    
    t1 = time_to_minutes(time1)
    t2 = time_to_minutes(time2)
    return abs(t2 - t1)

# Original route data with times
route_1_stops = [
    "Uppal Depot", "Peerzadiguda", "Uppal Ring Road", "Ramanthapur", "Nallakunta", 
    "Six Number Junction", "Shivam Road", "Vidhyanagar", "Ramnagar", "RTC X Road", 
    "Narayanaguda", "Himayath Nagar", "Liberty", "Khairatabad X Road", "Punjagutta", 
    "Ameerpet", "Mytrivanam / SR Nagar", "SR Nagar", "ESI", "Erragadda", "Bharath Nagar", 
    "Moosapet signal", "Kukatpally", "VV Nagar", "JNTU", "Nizampet X Road", "College Campus"
]
route_1_times = [
    "07:05", "07:10", "07:14", "07:17", "07:20", "07:20", "07:25", "07:30", "07:35", 
    "07:45", "07:50", "07:59", "08:05", "08:15", "08:20", "08:30", "08:33", "08:35", 
    "08:39", "08:42", "08:44", "08:45", "08:50", "08:55", "09:00", "09:05", "09:10"
]

route_2_stops = [
    "Kalyan Nagar", "Rajiv Nagar", "Borabanda", "Moti Nagar", "Erragadda", 
    "Bharath Nagar", "Moosapet signal", "Kukatpally", "KPHB Road No.1", 
    "KPHB Temple Bus-stop", "JNTU", "College Campus"
]
route_2_times = [
    "07:40", "07:43", "07:45", "07:50", "07:52", "07:55", "07:57", "08:10", 
    "08:15", "08:20", "08:30", "08:40"
]

route_3_stops = [
    "SAGAR X ROAD", "L. B. Nagar", "LB Nagar X Road", "Astalaxmi Arch", "Dilsukhnagar", 
    "Kothapet X Road", "Musharambagh", "Nalgonda X Road", "King Koti X Road", 
    "Khairatabad X Road", "Greenland Hotel", "Balkampet", "Sanath Nagar", 
    "Sanath Nagar – Challa Apartments", "Erragadda", "Bharath Nagar", "Kukatpally", 
    "JNTU", "College Campus"
]
route_3_times = [
    "07:25", "07:27", "07:30", "07:35", "07:40", "07:43", "07:45", "07:50", "07:55", 
    "08:05", "08:15", "08:20", "08:23", "08:24", "08:30", "08:35", "08:40", "08:45", "09:00"
]

# Add route connections
add_route_connections(route_1_stops, route_1_times)
add_route_connections(route_2_stops, route_2_times)
add_route_connections(route_3_stops, route_3_times)

# Add some cross-route connections for reachable nearby stops
# These represent transfer possibilities or alternate paths
cross_connections = [
    ("Erragadda", "Bharath Nagar", 2),  # Common in routes 1,2,3
    ("Bharath Nagar", "Kukatpally", 6),  # Common connection
    ("Kukatpally", "JNTU", 10),  # Common connection
    ("JNTU", "College Campus", 15),  # Final destination
    ("Khairatabad X Road", "Punjagutta", 5),  # Nearby stops
    ("Punjagutta", "Ameerpet", 10),  # Sequential connection
    ("Ameerpet", "SR Nagar", 5),  # Close stops
    ("Moosapet signal", "Kukatpally", 5),  # Alternative path
]

for stop1, stop2, time_cost in cross_connections:
    if stop1 in node_mapping and stop2 in node_mapping:
        idx1 = node_mapping[stop1]
        idx2 = node_mapping[stop2]
        # Only add if not already connected or if this is shorter
        if time_matrix[idx1][idx2] == INF or time_matrix[idx1][idx2] > time_cost:
            time_matrix[idx1][idx2] = time_cost
            time_matrix[idx2][idx1] = time_cost

# Generate student demand for each stop (1-4 students, excluding College Campus)
student_demand = {}
college_idx = node_mapping["College Campus"]
total_students = 0

for i, stop in enumerate(unique_stops):
    if i != college_idx:  # Don't assign students to destination
        demand = random.randint(1, 4)
        student_demand[stop] = demand
        total_students += demand
    else:
        student_demand[stop] = 0

print(f"Total students to transport: {total_students}")

# Convert infinite values to -1 for JSON serialization
time_matrix_json = []
for row in time_matrix:
    json_row = []
    for val in row:
        json_row.append(-1 if val == INF else val)
    time_matrix_json.append(json_row)

# Create the final dataset
dataset = {
    "network_info": {
        "total_nodes": num_nodes,
        "total_students": total_students,
        "destination": "College Campus",
        "destination_node_id": college_idx
    },
    "nodes": [
        {
            "node_id": i,
            "name": stop,
            "student_demand": student_demand[stop],
            "is_destination": (i == college_idx)
        }
        for i, stop in enumerate(unique_stops)
    ],
    "time_matrix": time_matrix_json,
    "node_mapping": node_mapping,
    "buses": [
        {"bus_id": 1, "capacity": 55},
        {"bus_id": 2, "capacity": 50}, 
        {"bus_id": 3, "capacity": 45}
    ],
    "original_routes": {
        "route_1": {
            "stops": route_1_stops,
            "times": route_1_times,
            "node_ids": [node_mapping[stop] for stop in route_1_stops if stop in node_mapping]
        },
        "route_2": {
            "stops": route_2_stops, 
            "times": route_2_times,
            "node_ids": [node_mapping[stop] for stop in route_2_stops if stop in node_mapping]
        },
        "route_3": {
            "stops": route_3_stops,
            "times": route_3_times, 
            "node_ids": [node_mapping[stop] for stop in route_3_stops if stop in node_mapping]
        }
    }
}

# Save the dataset
with open('unified_bus_network.json', 'w') as f:
    json.dump(dataset, f, indent=2)

# Create a simplified adjacency list for easier processing
adjacency_list = defaultdict(list)
for i in range(num_nodes):
    for j in range(num_nodes):
        if time_matrix[i][j] != INF and i != j:
            adjacency_list[i].append({
                "destination": j,
                "destination_name": unique_stops[j],
                "travel_time": time_matrix[i][j]
            })

with open('network_adjacency_list.json', 'w') as f:
    json.dump(dict(adjacency_list), f, indent=2)

# Print network statistics
print("\n=== NETWORK STATISTICS ===")
print(f"Total Nodes: {num_nodes}")
total_edges = sum(1 for i in range(num_nodes) for j in range(num_nodes) if time_matrix[i][j] != INF and i != j) // 2
print(f"Total Edges: {total_edges}")

# Print connection summary
print("\n=== NODE CONNECTIONS ===")
for i, stop in enumerate(unique_stops[:10]):  # Show first 10 for brevity
    connections = []
    for j in range(num_nodes):
        if time_matrix[i][j] != INF and i != j:
            connections.append(f"{unique_stops[j]} ({time_matrix[i][j]})")
    if connections:
        print(f"{stop:20} → {', '.join(connections[:3])}{'...' if len(connections) > 3 else ''}")

# Print stops with highest student demand
print("\n=== HIGH DEMAND STOPS ===")
demand_sorted = sorted(student_demand.items(), key=lambda x: x[1], reverse=True)
for stop, demand in demand_sorted[:8]:
    if demand > 0:
        print(f"{stop:25}: {demand} students")

print(f"\nFiles generated:")
print(f"- unified_bus_network.json (Complete network dataset)")
print(f"- network_adjacency_list.json (Graph adjacency representation)")
