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

colors = {
    3: '#E32017',  # Red
    4: '#00782A',  # Green  
    5: '#0019A8',  # Blue
    6: '#FFD320',  # Yellow
    7: '#9B0056',  # Magenta
    8: '#00A0B0'   # Cyan
}

G.add_node(hub, route='HUB')

for route_num, stops in routes.items():
    for i, stop in enumerate(stops):
        if stop != hub:
            G.add_node(stop, route=route_num)
        
        if i < len(stops) - 1:
            next_stop = stops[i + 1]
            G.add_edge(stop, next_stop, route=route_num, color=colors[route_num])

# Create curved route layouts
pos = {}
pos[hub] = (0, 0)

# Define route paths with curves and bends
route_paths = {
    3: [(2, 0), (4, 1), (6, 2), (8, 1), (10, 0), (12, -1), (14, -2), (16, -1), (18, 0), (20, 1), (22, 2), (24, 3), (26, 2), (28, 1), (30, 0), (32, -1), (34, 0), (36, 1), (38, 2)],
    4: [(0, 2), (1, 4), (2, 6), (1, 8), (0, 10), (-1, 12), (-2, 14), (-1, 16), (0, 18), (1, 20), (2, 22), (3, 24), (2, 26), (1, 28), (0, 30), (-1, 32), (0, 34), (1, 36), (2, 38), (3, 40), (4, 42), (5, 44), (6, 46), (7, 48), (8, 50), (9, 52), (10, 54)],
    5: [(-2, 0), (-4, -1), (-6, -2), (-8, -1), (-10, 0), (-12, 1), (-14, 2), (-16, 1), (-18, 0), (-20, -1), (-22, -2), (-24, -3), (-26, -2), (-28, -1), (-30, 0), (-32, 1), (-34, 0), (-36, -1), (-38, -2)],
    6: [(0, -2), (-1, -4), (-2, -6), (-1, -8), (0, -10), (1, -12), (2, -14), (1, -16), (0, -18), (-1, -20), (-2, -22), (-3, -24), (-2, -26), (-1, -28), (0, -30), (1, -32), (0, -34), (-1, -36), (-2, -38)],
    7: [(1.5, 1.5), (3, 3), (4, 5), (5, 7), (6, 9), (7, 11), (8, 13), (9, 15), (10, 17), (11, 19), (12, 21), (13, 23), (14, 25), (15, 27), (16, 29), (17, 31), (18, 33), (19, 35), (20, 37)],
    8: [(-1.5, -1.5), (-3, -3), (-4, -5), (-5, -7), (-6, -9), (-7, -11), (-8, -13), (-9, -15), (-10, -17), (-11, -19), (-12, -21), (-13, -23), (-14, -25)]
}

# Assign positions based on predefined paths
for route_num, stops in routes.items():
    path = route_paths[route_num]
    for i, stop in enumerate(stops):
        if stop != hub and i-1 < len(path):
            pos[stop] = path[i-1] if i > 0 else path[0]

# Create figure
fig, ax = plt.subplots(figsize=(32, 24))
ax.set_facecolor('#f8f8f8')

# Draw curved route lines
for route_num in routes.keys():
    stops = routes[route_num]
    route_positions = [pos[stop] for stop in stops if stop in pos]
    
    if len(route_positions) > 1:
        # Create smooth curves between points
        x_coords = [p[0] for p in route_positions]
        y_coords = [p[1] for p in route_positions]
        
        # Draw white outline
        ax.plot(x_coords, y_coords, color='white', linewidth=18, alpha=1.0, solid_capstyle='round')
        # Draw colored line
        ax.plot(x_coords, y_coords, color=colors[route_num], linewidth=14, alpha=1.0, solid_capstyle='round')

# Draw stations
for node in G.nodes():
    if node in pos:
        x, y = pos[node]
        
        if node == hub:
            # Central hub - large interchange
            circle = plt.Circle((x, y), 1.2, color='white', ec='black', linewidth=5, zorder=10)
            ax.add_patch(circle)
            ax.text(x, y, 'BVRITH\nCAMPUS', ha='center', va='center', 
                   fontsize=16, fontweight='bold', zorder=11)
        else:
            # Regular stations
            circle = plt.Circle((x, y), 0.6, color='white', ec='black', linewidth=3, zorder=8)
            ax.add_patch(circle)

# Add station labels with smart positioning
def clean_name(name):
    name = name.replace("COLLEGE CAMPUS", "").strip()
    replacements = {
        "X ROAD": "X RD", "X ROADS": "X RDS", "NAGAR": "NGR", 
        "COLONY": "COL", "MARKET": "MKT", "STATUE": "ST",
        "LINGAMPALLY": "LNGMPLY", "QUTHBULLAPUR": "QUTHBLPR"
    }
    for old, new in replacements.items():
        name = name.replace(old, new)
    
    if len(name) > 10:
        words = name.split()
        if len(words) > 1:
            return f"{words[0]}\n{' '.join(words[1:])}"[:15]
        else:
            return name[:10]
    return name

for node in G.nodes():
    if node != hub and node in pos:
        x, y = pos[node]
        name = clean_name(node)
        
        # Position labels away from center
        if x > 0:
            ha, offset_x = 'left', 1.0
        else:
            ha, offset_x = 'right', -1.0
            
        if y > 0:
            va, offset_y = 'bottom', 1.0
        else:
            va, offset_y = 'top', -1.0
        
        ax.text(x + offset_x, y + offset_y, name, ha=ha, va=va, 
               fontsize=9, fontweight='bold', 
               bbox=dict(boxstyle='round,pad=0.3', facecolor='white', 
                        edgecolor='gray', alpha=0.9))

# Legend
legend_x = -45
legend_y = 50

ax.text(legend_x, legend_y + 5, 'ROUTE LINES', fontsize=18, fontweight='bold')

for i, (route_num, color) in enumerate(colors.items()):
    y_pos = legend_y - i * 4
    
    # Line sample
    ax.plot([legend_x, legend_x + 6], [y_pos, y_pos], 
           color='white', linewidth=18, solid_capstyle='round')
    ax.plot([legend_x, legend_x + 6], [y_pos, y_pos], 
           color=color, linewidth=14, solid_capstyle='round')
    
    stop_count = len(routes[route_num]) - 1
    ax.text(legend_x + 8, y_pos, f'Route {route_num} Line ({stop_count} stops)', 
           va='center', fontsize=14, fontweight='bold')

# Set proper limits
all_x = [pos[node][0] for node in pos if node in pos]
all_y = [pos[node][1] for node in pos if node in pos]

ax.set_xlim(min(all_x) - 10, max(all_x) + 10)
ax.set_ylim(min(all_y) - 10, max(all_y) + 10)

ax.set_title('BVRITH Bus Network - Curved Route Map', fontsize=32, fontweight='bold', pad=50)
ax.grid(True, alpha=0.1, linestyle='-', linewidth=0.5)
ax.set_aspect('equal')
ax.axis('off')

plt.tight_layout()
plt.savefig('bvrith_curved_routes.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.show()

print("Curved Route Map Generated!")
print(f"Total stations: {G.number_of_nodes()}")
for route_num, stops in routes.items():
    print(f"Route {route_num}: {len(stops)} stations")
