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

# High contrast colors
colors = {
    3: '#DC143C',  # Crimson
    4: '#228B22',  # Forest Green  
    5: '#4169E1',  # Royal Blue
    6: '#FF8C00',  # Dark Orange
    7: '#8B008B',  # Dark Magenta
    8: '#008B8B'   # Dark Cyan
}

G.add_node(hub, route='HUB')

for route_num, stops in routes.items():
    for i, stop in enumerate(stops):
        if stop != hub:
            G.add_node(stop, route=route_num)
        
        if i < len(stops) - 1:
            next_stop = stops[i + 1]
            G.add_edge(stop, next_stop, route=route_num, color=colors[route_num])

# Improved positioning with more spacing
pos = {}
pos[hub] = (0, 0)

directions = [
    (1, 0),      # Route 3: East
    (0, 1),      # Route 4: North
    (-1, 0),     # Route 5: West
    (0, -1),     # Route 6: South
    (0.8, 0.6),  # Route 7: Northeast
    (-0.8, -0.6) # Route 8: Southwest
]

grid_size = 3  # Increased spacing

for route_num, stops in routes.items():
    direction = directions[route_num - 3]
    
    for i, stop in enumerate(stops):
        if stop != hub:
            distance = (i + 1) * grid_size
            x = direction[0] * distance
            y = direction[1] * distance
            
            # Better separation for parallel routes
            if route_num in [3, 5]:
                y += (route_num - 4) * 1.5
            elif route_num in [4, 6]:
                x += (route_num - 5) * 1.5
            
            pos[stop] = (x, y)

# Create larger figure
fig, ax = plt.subplots(figsize=(28, 20))
ax.set_facecolor('#f5f5f5')

# Draw thick route lines with white outline
for route_num in routes.keys():
    route_edges = [(u, v) for u, v, d in G.edges(data=True) if d['route'] == route_num]
    
    # White outline (thicker)
    nx.draw_networkx_edges(G, pos, edgelist=route_edges, 
                          edge_color='white', width=15, alpha=1.0)
    
    # Colored line (thinner)
    nx.draw_networkx_edges(G, pos, edgelist=route_edges, 
                          edge_color=colors[route_num], width=12, alpha=1.0)

# Draw stations with better visibility
for node in G.nodes():
    x, y = pos[node]
    
    if node == hub:
        # Large central hub
        circle = plt.Circle((x, y), 0.8, color='white', ec='black', linewidth=4, zorder=10)
        ax.add_patch(circle)
        ax.text(x, y, 'BVRITH\nHUB', ha='center', va='center', 
               fontsize=14, fontweight='bold', zorder=11)
    else:
        # Station circles
        circle = plt.Circle((x, y), 0.4, color='white', ec='black', linewidth=3, zorder=8)
        ax.add_patch(circle)

# Simplified station names with smart positioning
def simplify_name(name):
    name = name.replace("COLLEGE CAMPUS", "").strip()
    # Remove common words and shorten
    replacements = {
        "X ROAD": "X RD", "X ROADS": "X RDS", "NAGAR": "NGR", 
        "COLONY": "COL", "MARKET": "MKT", "STATUE": "ST"
    }
    for old, new in replacements.items():
        name = name.replace(old, new)
    
    if len(name) > 12:
        words = name.split()
        if len(words) > 1:
            return f"{words[0]}\n{words[1]}"
        else:
            return name[:12]
    return name

# Position labels to avoid overlap
for node in G.nodes():
    if node != hub:
        x, y = pos[node]
        name = simplify_name(node)
        
        # Smart label positioning based on quadrant
        if x > 0 and y >= 0:    # Top right
            ha, va, offset = 'left', 'bottom', (0.6, 0.6)
        elif x <= 0 and y > 0:  # Top left
            ha, va, offset = 'right', 'bottom', (-0.6, 0.6)
        elif x < 0 and y <= 0:  # Bottom left
            ha, va, offset = 'right', 'top', (-0.6, -0.6)
        else:                   # Bottom right
            ha, va, offset = 'left', 'top', (0.6, -0.6)
        
        ax.text(x + offset[0], y + offset[1], name, ha=ha, va=va, 
               fontsize=10, fontweight='bold', 
               bbox=dict(boxstyle='round,pad=0.3', facecolor='white', 
                        edgecolor='gray', alpha=0.9))

# Improved legend
legend_x = min([pos[node][0] for node in pos]) - 5
legend_y = max([pos[node][1] for node in pos])

ax.text(legend_x, legend_y + 2, 'ROUTE LINES', fontsize=16, fontweight='bold')

for i, (route_num, color) in enumerate(colors.items()):
    y_pos = legend_y - i * 1.5
    
    # Thick line sample
    ax.plot([legend_x, legend_x + 2], [y_pos, y_pos], 
           color='white', linewidth=15)
    ax.plot([legend_x, legend_x + 2], [y_pos, y_pos], 
           color=color, linewidth=12)
    
    stop_count = len(routes[route_num]) - 1
    ax.text(legend_x + 2.5, y_pos, f'Route {route_num} ({stop_count} stops)', 
           va='center', fontsize=12, fontweight='bold')

# Set limits with padding
all_x = [pos[node][0] for node in pos]
all_y = [pos[node][1] for node in pos]
padding = 3

ax.set_xlim(min(all_x) - padding - 5, max(all_x) + padding)
ax.set_ylim(min(all_y) - padding, max(all_y) + padding)

ax.set_title('BVRITH Bus Network - Tube Map', fontsize=28, fontweight='bold', pad=40)
ax.grid(True, alpha=0.2, linestyle='-', linewidth=0.5)
ax.set_aspect('equal')
ax.axis('off')

plt.tight_layout()
plt.savefig('bvrith_tube_map_clear.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.show()

print("Improved BVRITH Tube Map Generated!")
print(f"Total stations: {G.number_of_nodes()}")
for route_num, stops in routes.items():
    print(f"Route {route_num}: {len(stops)} stations")
