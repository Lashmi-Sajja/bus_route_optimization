import networkx as nx
import matplotlib.pyplot as plt
import json
import numpy as np

# Load all route data
routes = {}

with open('route_data_3.json', 'r') as f:
    routes[3] = json.load(f)['routes']['route_3']['stops']

with open('route_data_4.json', 'r') as f:
    routes[4] = json.load(f)['routes']['route_4']['stops']

with open('route_data_6.json', 'r') as f:
    routes[5] = json.load(f)['routes']['route_8']['stops']

with open('route_data_5.json', 'r') as f:
    routes[6] = json.load(f)['routes']['route_7']['stops']

routes[7] = [
    "COLLEGE CAMPUS", "GSM MALL", "MYTHRINAGAR", "DEEPTHISRINAGAR", "MIYAPUR",
    "MYHOME", "MADINAGUDA", "GANGARAM", "CHANDANAGAR", "LINGAMPALLY X ROADS",
    "LINGAMPALLY BHEL GATE", "LINGAMPALLY VIJETHA", "BHEL MIG", "BHEL LIG",
    "RC PURAM", "PATANCHERU", "ISNAPUR X ROAD", "MUTHANGI", "ODF"
]

routes[8] = [
    "COLLEGE CAMPUS", "LAKDAWALA", "OLD ALWAL", "BOLLARAM", "VENKATAPURAM",
    "IG STATUE", "SUCHITHRA", "GODAVARI HOME", "QUTHBULLAPUR X ROAD",
    "SHAPUR", "JEEDIMETLA", "SURARAM", "PRAGATHI NAGAR", "BACHUPALLY"
]

G = nx.Graph()
hub = "COLLEGE CAMPUS"

# Tube map colors - London Underground style
colors = {
    3: '#E32017',  # Central Line Red
    4: '#00782A',  # District Line Green  
    5: '#0019A8',  # Piccadilly Line Blue
    6: '#FFD320',  # Circle Line Yellow
    7: '#9B0056',  # Metropolitan Line Magenta
    8: '#00A0B0'   # Waterloo & City Line Teal
}

G.add_node(hub, route='HUB')

# Add routes with sequential connections
for route_num, stops in routes.items():
    for i, stop in enumerate(stops):
        if stop != hub:
            G.add_node(stop, route=route_num)
        
        if i < len(stops) - 1:
            next_stop = stops[i + 1]
            G.add_edge(stop, next_stop, route=route_num, color=colors[route_num])

# Tube map positioning - grid-based with straight lines
pos = {}
pos[hub] = (0, 0)  # Central hub

# Define 6 directions for tube lines (like London Underground)
directions = [
    (1, 0),    # Route 3: East
    (0, 1),    # Route 4: North
    (-1, 0),   # Route 5: West
    (0, -1),   # Route 6: South
    (0.7, 0.7),   # Route 7: Northeast
    (-0.7, -0.7)  # Route 8: Southwest
]

grid_size = 2

for route_num, stops in routes.items():
    direction = directions[route_num - 3]
    
    for i, stop in enumerate(stops):
        if stop != hub:
            # Create straight line positioning
            distance = (i + 1) * grid_size
            x = direction[0] * distance
            y = direction[1] * distance
            
            # Add slight offset for parallel sections
            if route_num in [3, 5]:  # Horizontal lines
                y += (route_num - 4) * 0.3
            elif route_num in [4, 6]:  # Vertical lines  
                x += (route_num - 5) * 0.3
            
            pos[stop] = (x, y)

# Create tube map visualization
fig, ax = plt.subplots(figsize=(20, 16))
ax.set_facecolor('#f8f8f8')

# Draw tube lines with thick colored lines
for route_num in routes.keys():
    route_edges = [(u, v) for u, v, d in G.edges(data=True) if d['route'] == route_num]
    
    # Draw thick tube lines
    nx.draw_networkx_edges(G, pos, edgelist=route_edges, 
                          edge_color=colors[route_num], width=8, alpha=0.9)
    
    # Add white outline for better visibility
    nx.draw_networkx_edges(G, pos, edgelist=route_edges, 
                          edge_color='white', width=10, alpha=0.7)

# Draw stations
for node in G.nodes():
    x, y = pos[node]
    
    if node == hub:
        # Central hub - large white circle with black border
        circle = plt.Circle((x, y), 0.4, color='white', ec='black', linewidth=3, zorder=10)
        ax.add_patch(circle)
        ax.text(x, y, 'BVRITH', ha='center', va='center', fontsize=12, fontweight='bold', zorder=11)
    else:
        # Regular stations - smaller white circles
        circle = plt.Circle((x, y), 0.2, color='white', ec='black', linewidth=2, zorder=8)
        ax.add_patch(circle)

# Add station labels with better positioning
for node in G.nodes():
    if node != hub:
        x, y = pos[node]
        
        # Clean up station names
        name = node.replace("COLLEGE CAMPUS", "").strip()
        if len(name) > 15:
            words = name.split()
            if len(words) > 2:
                name = f"{words[0]} {words[1]}\n{' '.join(words[2:])}"
        
        # Position labels to avoid overlap
        offset_x, offset_y = 0.5, 0.3
        if x < 0: offset_x = -0.5
        if y < 0: offset_y = -0.3
        
        ax.text(x + offset_x, y + offset_y, name, ha='center', va='center', 
               fontsize=8, fontweight='bold', 
               bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.8))

# Add tube map legend
legend_y = max([pos[node][1] for node in pos]) + 2
for i, (route_num, color) in enumerate(colors.items()):
    y_pos = legend_y - i * 0.8
    
    # Draw line sample
    ax.plot([min([pos[node][0] for node in pos]) - 2, min([pos[node][0] for node in pos]) - 1], 
           [y_pos, y_pos], color=color, linewidth=8)
    
    # Add route info
    stop_count = len(routes[route_num]) - 1
    ax.text(min([pos[node][0] for node in pos]) - 0.5, y_pos, 
           f'Route {route_num} Line ({stop_count} stops)', 
           va='center', fontsize=11, fontweight='bold')

# Style the plot like a tube map
ax.set_xlim(min([pos[node][0] for node in pos]) - 3, max([pos[node][0] for node in pos]) + 3)
ax.set_ylim(min([pos[node][1] for node in pos]) - 3, max([pos[node][1] for node in pos]) + 3)

ax.set_title('BVRITH Bus Network - Tube Map', fontsize=24, fontweight='bold', pad=30)
ax.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)
ax.set_aspect('equal')
ax.axis('off')

plt.tight_layout()
plt.savefig('bvrith_tube_map.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.show()

print("BVRITH Tube Map Generated!")
print(f"Total stations: {G.number_of_nodes()}")
print(f"Total connections: {G.number_of_edges()}")
for route_num, stops in routes.items():
    print(f"Route {route_num}: {len(stops)} stations")
