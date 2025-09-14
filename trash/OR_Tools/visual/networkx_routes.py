import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import json

# Load route data
with open('sample_route_data.json', 'r') as f:
    route_data = json.load(f)

# Create the bus network graph
G = nx.Graph()

# Add Route 1 stops
route1_stops = route_data['route_1']['stops']
for stop in route1_stops:
    stop_type = stop.get('type', 'normal')
    if stop.get('shared'):
        stop_type = 'shared'
    G.add_node(stop['name'], students=stop['students'], route=[1], type=stop_type)

# Add Route 2 stops
route2_stops = route_data['route_2']['stops']
for stop in route2_stops:
    stop_type = stop.get('type', 'normal')
    if stop.get('shared'):
        stop_type = 'shared'
    
    if stop['name'] not in G.nodes():
        G.add_node(stop['name'], students=stop['students'], route=[2], type=stop_type)
    else:
        # Update shared stops to include both routes
        G.nodes[stop['name']]['route'].append(2)

# Add Route 1 edges (connect consecutive stops)
for i in range(len(route1_stops) - 1):
    G.add_edge(route1_stops[i]['name'], route1_stops[i+1]['name'], route=1, color='#3498db')

# Add Route 2 edges (connect consecutive stops)
for i in range(len(route2_stops) - 1):
    G.add_edge(route2_stops[i]['name'], route2_stops[i+1]['name'], route=2, color='#e74c3c')

# Create the visualization
plt.figure(figsize=(20, 12))
plt.title("Optimized Bus Network - Metro Style\nRoutes 1 & 2 | NetworkX Visualization", 
          fontsize=20, fontweight='bold', pad=20)

# Generate positions automatically using spring layout
pos = nx.spring_layout(G, k=3, iterations=50, seed=42)

# Adjust positions to create metro-style horizontal layout
all_nodes = list(G.nodes())
route1_nodes = [stop['name'] for stop in route1_stops]
route2_nodes = [stop['name'] for stop in route2_stops if stop['name'] not in route1_nodes]

# Position Route 1 horizontally at top
for i, node in enumerate(route1_nodes):
    pos[node] = (i * 2, 2)

# Position Route 2 horizontally at bottom
route2_x_start = 0
for i, node in enumerate(route2_nodes):
    pos[node] = (route2_x_start + i * 2.5, 0)

# Adjust shared stops to middle
shared_stops = route_data.get('shared_stops', [])
for stop in shared_stops:
    if stop in pos:
        x, y = pos[stop]
        pos[stop] = (x, 1)  # Middle position

# Draw edges by route
route1_edge_list = [(u, v) for u, v, d in G.edges(data=True) if d.get('route') == 1]
route2_edge_list = [(u, v) for u, v, d in G.edges(data=True) if d.get('route') == 2]

# Draw Route 1 (Blue Line)
nx.draw_networkx_edges(G, pos, edgelist=route1_edge_list, 
                      edge_color='#3498db', width=8, alpha=0.8)

# Draw Route 2 (Red Line)  
nx.draw_networkx_edges(G, pos, edgelist=route2_edge_list,
                      edge_color='#e74c3c', width=8, alpha=0.8)

# Prepare node colors and sizes
node_colors = []
node_sizes = []
for node in G.nodes():
    node_type = G.nodes[node]['type']
    if node_type == 'depot':
        node_colors.append('#2c3e50')
        node_sizes.append(2000)
    elif node_type == 'shared':
        node_colors.append('#f39c12')
        node_sizes.append(1800)
    else:
        routes = G.nodes[node]['route']
        if 1 in routes:
            node_colors.append('#3498db')
        else:
            node_colors.append('#e74c3c')
        node_sizes.append(1500)

# Draw nodes
nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=node_sizes,
                      edgecolors='white', linewidths=3)

# Add student count labels on nodes
node_labels = {}
for node in G.nodes():
    students = G.nodes[node]['students']
    if G.nodes[node]['type'] == 'depot':
        node_labels[node] = 'COLLEGE'
    elif G.nodes[node]['type'] == 'shared':
        node_labels[node] = f'SHARED\n{students}'
    else:
        node_labels[node] = str(students)

nx.draw_networkx_labels(G, pos, node_labels, font_size=12, font_weight='bold', 
                       font_color='white')

# Add stop names below nodes with better visibility
stop_name_pos = {node: (x, y-0.5) for node, (x, y) in pos.items()}
stop_names = {node: node.replace(' ', '\n') for node in G.nodes()}

# Draw all stop names with white background for visibility
for node, label in stop_names.items():
    x, y = stop_name_pos[node]
    plt.text(x, y, label, fontsize=12, fontweight='bold', color='black', 
             ha='center', va='center',
             bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='gray', alpha=0.9))

# Create legend
legend_elements = [
    patches.Patch(color='#3498db', label=f'Route 1 - {route_data["route_1"]["total_students"]} students'),
    patches.Patch(color='#e74c3c', label=f'Route 2 - {route_data["route_2"]["total_students"]} students'),
    patches.Patch(color='#f39c12', label='Shared Stops'),
    patches.Patch(color='#2c3e50', label='Depot (College Campus)')
]

plt.legend(handles=legend_elements, loc='upper right', fontsize=12, 
          title='Bus Network Legend', title_fontsize=14)

# Add summary statistics in bottom left
total_students = route_data["route_1"]["total_students"] + route_data["route_2"]["total_students"]
stats_text = f"""
OPTIMIZATION SUMMARY
━━━━━━━━━━━━━━━━━━━━━━━━
Total Students: {total_students}
Active Buses: 2
Route 1 Stops: {len(route1_stops)}
Route 2 Stops: {len(route2_stops)}
Bus Capacity: {route_data.get('bus_capacity', 55)} each
"""

plt.text(0.02, 0.02, stats_text, transform=plt.gca().transAxes, 
         fontsize=11, verticalalignment='bottom', fontweight='bold',
         bbox=dict(boxstyle='round,pad=0.5', facecolor='lightgray', alpha=0.8))

# Remove axes and clean up
plt.axis('off')
plt.tight_layout()

# Save the visualization
plt.savefig('metro_network_visualization.png', 
            dpi=300, bbox_inches='tight', facecolor='white')

plt.show()

print("Metro-style bus network visualization created!")
print(f"Route 1: {route_data['route_1']['total_students']} students across {len(route1_stops)} stops")
print(f"Route 2: {route_data['route_2']['total_students']} students across {len(route2_stops)} stops") 
print("Data loaded from: sample_route_data.json")
print("Saved as: metro_network_visualization.png")
