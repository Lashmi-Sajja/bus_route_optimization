import networkx as nx
import matplotlib.pyplot as plt
import json
import numpy as np

# Load route data from JSON files
routes = {}

# Routes 3,4,5,6 from JSON files
with open('route345678/route_data_3.json', 'r') as f:
    routes[3] = json.load(f)['routes']['route_3']['stops']

with open('route345678/route_data_4.json', 'r') as f:
    routes[4] = json.load(f)['routes']['route_4']['stops']

with open('route345678/route_data_6.json', 'r') as f:
    routes[5] = json.load(f)['routes']['route_8']['stops']

with open('route345678/route_data_5.json', 'r') as f:
    routes[6] = json.load(f)['routes']['route_7']['stops']

# Routes 7,8 hardcoded
routes[7] = [
    "BVRITH", "GSM MALL", "MYTHRINAGAR", "DEEPTHISRINAGAR", "MIYAPUR",
    "MYHOME", "MADINAGUDA", "GANGARAM", "CHANDANAGAR", "LINGAMPALLY X ROADS",
    "LINGAMPALLY BHEL GATE", "LINGAMPALLY VIJETHA", "BHEL MIG", "BHEL LIG",
    "RC PURAM", "PATANCHERU", "ISNAPUR X ROAD", "MUTHANGI", "ODF"
]

routes[8] = [
    "BVRITH", "LAKDAWALA", "OLD ALWAL", "BOLLARAM", "VENKATAPURAM",
    "IG STATUE", "SUCHITHRA", "GODAVARI HOME", "QUTHBULLAPUR X ROAD",
    "SHAPUR", "JEEDIMETLA", "SURARAM", "PRAGATHI NAGAR", "BACHUPALLY"
]

# Routes 9,10,13,14,15 from tube_map_fixed.py
routes[9] = ['BVRITH', 'Y JUNCTION & KUKATPALLY METRO', 'KUKATPALLY', 'MOOSAPET SIGNAL', 'ERRAGADDA', 'ESI', 'YOUSUF GUDA CHECKPOST', 'KRISHNA NAGAR', 'JUBLI HILLS CHECK POST', 'Banjara hills (Road no:12)', 'MEHADIPATNAM']

routes[10] = ['BVRITH', 'JNTU', 'ERRAGADDA', 'SR NAGAR', 'AMEERPET', 'PUNJAGUTTA', 'NARAYANAGUDA', 'RTC X ROAD', 'RAMNAGAR', 'SHIVAM ROAD', 'RAMANTHAAPUR', 'UPPAL depot']

routes[13] = ['BVRITH', 'KPHB TEMPLE BUSSTOP', 'LODHA APARTMENT', 'MOOSAPET SIGNAL', 'RAINBOW VISTAS', 'ERRAGADDA', 'MOTI NAGAR', 'BORABANDA', 'KALYAN NAGAR', 'REHMATH NAGAR']

routes[14] = ['BVRITH', 'NIZAMPET X ROAD', 'JNTU', 'MIYAPUR BUS DEPOT', 'KS BAKERS', 'BACHUPALLY', 'COCOLA (Coca-Cola)', 'JP NAGAR', 'MIYAPUR ALLYWYN X ROAD', 'MADINAGUDA (Deepthisrinagar)', 'MADINAGUDA (Mythrinagar)', 'MADINAGUDA (MYHOME)', 'HAFEEZPET', 'KONDAPUR -RTO', 'KONDAPUR', 'KOTHAGUDA X ROAD', 'SRIRAMNAGAR HOSPITAL', 'CHIREC', 'CHITTARAMMA TEMPLE', 'HCU DEPOT', 'GACHIBOWLI', 'NARSINGI', 'MASIDBANDA', 'MANIKONDA', 'DARGA']

routes[15] = ['BVRITH', 'GSM Mall (Madinaguda)', 'Bajaj Electronics (Chandanagar)', 'Lingampally (BHEL GATE)', 'LINGAMPALLY(vijetha)', 'Ratnadeep (Beeramguda)', 'Vijetha (Beeramguda)', 'Boskin and Robins (Beeramguda)', 'Trends (Beeramguda)', 'Navya Colony Road (Beeramguda)', 'BHEL Metro Enclave (Beeramguda)', 'BHEL (LIG)', 'BHEL MIG', 'R C PURAM', 'BEERAMMAGUDA']

# Load routes 1,2,11,12 from JSON files
with open('routes/1,2,11,12/route_data_1.json', 'r') as f:
    data = json.load(f)
    route_key = list(data['routes'].keys())[0]
    stops = data['routes'][route_key]['stops']
    stops[0] = 'BVRITH'
    routes[1] = stops

with open('routes/1,2,11,12/route_data_2.json', 'r') as f:
    data = json.load(f)
    route_key = list(data['routes'].keys())[0]
    stops = data['routes'][route_key]['stops']
    stops[0] = 'BVRITH'
    routes[2] = stops

with open('routes/1,2,11,12/route_data_11.json', 'r') as f:
    data = json.load(f)
    route_key = list(data['routes'].keys())[0]
    stops = data['routes'][route_key]['stops']
    stops[0] = 'BVRITH'
    routes[11] = stops

with open('routes/1,2,11,12/route_data_12.json', 'r') as f:
    data = json.load(f)
    route_key = list(data['routes'].keys())[0]
    stops = data['routes'][route_key]['stops']
    stops[0] = 'BVRITH'
    routes[12] = stops

# Standardize hub name
hub = "BVRITH"
for route_num in routes:
    if routes[route_num][0] in ["COLLEGE CAMPUS", "BVRITH"]:
        routes[route_num][0] = hub

G = nx.Graph()

# Extended color palette for 15 routes - Dull/Muted London Underground Style
colors = {
    1: '#8b4444',   # Dull Red
    2: '#4a5a7a',   # Dull Blue  
    3: '#7a4444',   # Dull Dark Red
    4: '#5a7a5a',   # Dull Green
    5: '#4a4a7a',   # Dull Purple
    6: '#b8a44a',   # Dull Yellow
    7: '#8b4a6b',   # Dull Pink
    8: '#4a7a7a',   # Dull Teal
    9: '#b8704a',   # Dull Orange
    10: '#7a5a4a',  # Dull Brown
    11: '#6b7a4a',  # Dull Olive
    12: '#7a4a7a',  # Dull Magenta
    13: '#6b3a3a',  # Dull Maroon
    14: '#5a4a7a',  # Dull Indigo
    15: '#8b5a7a'   # Dull Rose
}

G.add_node(hub, route='HUB')

for route_num, stops in routes.items():
    for i, stop in enumerate(stops):
        if stop != hub:
            G.add_node(stop, route=route_num)
        
        if i < len(stops) - 1:
            next_stop = stops[i + 1]
            G.add_edge(stop, next_stop, route=route_num, color=colors[route_num])

# Create comprehensive curved route layouts
pos = {}
pos[hub] = (0, 0)

# Define route paths with curves and bends for all 15 routes
route_paths = {
    # Original curved routes (3,4,5,6,7,8)
    3: [(2, 0), (4, 1), (6, 2), (8, 1), (10, 0), (12, -1), (14, -2), (16, -1), (18, 0), (20, 1), (22, 2), (24, 3), (26, 2), (28, 1), (30, 0), (32, -1), (34, 0), (36, 1), (38, 2)],
    4: [(0, 2), (1, 4), (2, 6), (1, 8), (0, 10), (-1, 12), (-2, 14), (-1, 16), (0, 18), (1, 20), (2, 22), (3, 24), (2, 26), (1, 28), (0, 30), (-1, 32), (0, 34), (1, 36), (2, 38), (3, 40), (4, 42), (5, 44), (6, 46), (7, 48), (8, 50), (9, 52), (10, 54)],
    5: [(-2, 0), (-4, -1), (-6, -2), (-8, -1), (-10, 0), (-12, 1), (-14, 2), (-16, 1), (-18, 0), (-20, -1), (-22, -2), (-24, -3), (-26, -2), (-28, -1), (-30, 0), (-32, 1), (-34, 0), (-36, -1), (-38, -2)],
    6: [(0, -2), (-1, -4), (-2, -6), (-1, -8), (0, -10), (1, -12), (2, -14), (1, -16), (0, -18), (-1, -20), (-2, -22), (-3, -24), (-2, -26), (-1, -28), (0, -30), (1, -32), (0, -34), (-1, -36), (-2, -38)],
    7: [(1.5, 1.5), (3, 3), (4, 5), (5, 7), (6, 9), (7, 11), (8, 13), (9, 15), (10, 17), (11, 19), (12, 21), (13, 23), (14, 25), (15, 27), (16, 29), (17, 31), (18, 33), (19, 35), (20, 37)],
    8: [(-1.5, -1.5), (-3, -3), (-4, -5), (-5, -7), (-6, -9), (-7, -11), (-8, -13), (-9, -15), (-10, -17), (-11, -19), (-12, -21), (-13, -23), (-14, -25)],
    
    # Radial routes (9,10,13,14,15) with curves
    9: [(3, -1), (6, -2), (9, -1), (12, 0), (15, 1), (18, 0), (21, -1), (24, -2), (27, -1), (30, 0), (33, 1)],
    10: [(2, 2), (4, 4), (6, 6), (8, 8), (10, 10), (12, 12), (14, 14), (16, 16), (18, 18), (20, 20), (22, 22), (24, 24)],
    13: [(-3, 1), (-6, 2), (-9, 1), (-12, 0), (-15, -1), (-18, 0), (-21, 1), (-24, 2), (-27, 1), (-30, 0)],
    14: [(1, -3), (2, -6), (3, -9), (4, -12), (5, -15), (6, -18), (7, -21), (8, -24), (9, -27), (10, -30), (11, -33), (12, -36), (13, -39), (14, -42), (15, -45), (16, -48), (17, -51), (18, -54), (19, -57), (20, -60), (21, -63), (22, -66), (23, -69), (24, -72), (25, -75)],
    15: [(-1, -3), (-2, -6), (-3, -9), (-4, -12), (-5, -15), (-6, -18), (-7, -21), (-8, -24), (-9, -27), (-10, -30), (-11, -33), (-12, -36), (-13, -39), (-14, -42)],
    
    # Geometric routes (1,2,11,12)
    1: [(0, -3), (0, -6), (0, -9), (0, -12), (0, -15), (0, -18), (0, -21), (0, -24), (0, -27), (0, -30), (0, -33), (0, -36), (0, -39), (0, -42), (0, -45), (0, -48), (0, -51), (0, -54)],
    2: [(3, 0), (6, 0), (9, 0), (12, 0), (15, 0), (18, 0), (21, 0), (24, 0), (27, 0), (30, 0), (33, 0), (36, 0), (39, 0), (42, 0), (45, 0), (48, 0)],
    11: [(2, -2), (4, -4), (6, -6), (8, -8), (10, -10), (12, -12), (14, -14), (16, -16), (18, -18), (20, -20), (22, -22), (24, -24), (26, -26), (28, -28), (30, -30), (32, -32), (34, -34), (36, -36), (38, -38), (40, -40), (42, -42)],
    12: [(2.5, -1.5), (5, -3), (7.5, -4.5), (10, -6), (12.5, -7.5), (15, -9), (17.5, -10.5), (20, -12), (22.5, -13.5), (25, -15), (27.5, -16.5), (30, -18), (32.5, -19.5), (35, -21), (37.5, -22.5), (40, -24)]
}

# Assign positions based on predefined paths
for route_num, stops in routes.items():
    if route_num in route_paths:
        path = route_paths[route_num]
        for i, stop in enumerate(stops):
            if stop != hub and i-1 < len(path):
                pos[stop] = path[i-1] if i > 0 else path[0]

# Create figure with vintage London Underground styling
fig, ax = plt.subplots(figsize=(40, 30))
ax.set_facecolor('#f2ede4')  # Vintage beige background

# Draw curved route lines
for route_num in routes.keys():
    stops = routes[route_num]
    route_positions = [pos[stop] for stop in stops if stop in pos]
    
    if len(route_positions) > 1:
        x_coords = [p[0] for p in route_positions]
        y_coords = [p[1] for p in route_positions]
        
        # Draw vintage-style outline and colored line
        ax.plot(x_coords, y_coords, color='#f2ede4', linewidth=18, alpha=1.0, solid_capstyle='round')
        ax.plot(x_coords, y_coords, color=colors[route_num], linewidth=14, alpha=1.0, solid_capstyle='round')

# Draw stations
for node in G.nodes():
    if node in pos:
        x, y = pos[node]
        
        if node == hub:
            # Central hub - vintage style
            circle = plt.Circle((x, y), 1.5, color='#f2ede4', ec='#2c1810', linewidth=6, zorder=10)
            ax.add_patch(circle)
            ax.text(x, y, 'BVRITH\nCAMPUS', ha='center', va='center', 
                   fontsize=18, fontweight='bold', color='#2c1810', zorder=11)
        else:
            # Regular stations - vintage style
            circle = plt.Circle((x, y), 0.6, color='#f2ede4', ec='#2c1810', linewidth=3, zorder=8)
            ax.add_patch(circle)

# Add station labels with smart positioning
def clean_name(name):
    name = name.replace("COLLEGE CAMPUS", "").replace("BVRITH", "").strip()
    replacements = {
        "X ROAD": "X RD", "X ROADS": "X RDS", "NAGAR": "NGR", 
        "COLONY": "COL", "MARKET": "MKT", "STATUE": "ST",
        "LINGAMPALLY": "LNGMPLY", "QUTHBULLAPUR": "QUTHBLPR"
    }
    for old, new in replacements.items():
        name = name.replace(old, new)
    
    if len(name) > 12:
        words = name.split()
        if len(words) > 1:
            return f"{words[0]}\n{' '.join(words[1:])}"[:18]
        else:
            return name[:12]
    return name

for node in G.nodes():
    if node != hub and node in pos:
        x, y = pos[node]
        name = clean_name(node)
        
        # Position labels away from center
        if x > 0:
            ha, offset_x = 'left', 1.2
        else:
            ha, offset_x = 'right', -1.2
            
        if y > 0:
            va, offset_y = 'bottom', 1.2
        else:
            va, offset_y = 'top', -1.2
        
        ax.text(x + offset_x, y + offset_y, name, ha=ha, va=va, 
               fontsize=8, fontweight='bold', color='#2c1810',
               bbox=dict(boxstyle='round,pad=0.3', facecolor='#f2ede4', 
                        edgecolor='#8b4513', alpha=0.9))

# Legend with vintage styling
legend_x = -60
legend_y = 60

ax.text(legend_x, legend_y + 8, 'ROUTE LINES', fontsize=20, fontweight='bold', color='#2c1810')

for i, (route_num, color) in enumerate(colors.items()):
    y_pos = legend_y - i * 3.5
    
    # Vintage-style line sample
    ax.plot([legend_x, legend_x + 8], [y_pos, y_pos], 
           color='#f2ede4', linewidth=18, solid_capstyle='round')
    ax.plot([legend_x, legend_x + 8], [y_pos, y_pos], 
           color=color, linewidth=14, solid_capstyle='round')
    
    stop_count = len(routes[route_num]) - 1
    ax.text(legend_x + 10, y_pos, f'Route {route_num} Line ({stop_count} stops)', 
           va='center', fontsize=12, fontweight='bold', color='#2c1810')

# Set proper limits
all_x = [pos[node][0] for node in pos if node in pos]
all_y = [pos[node][1] for node in pos if node in pos]

ax.set_xlim(min(all_x) - 15, max(all_x) + 15)
ax.set_ylim(min(all_y) - 15, max(all_y) + 15)

ax.set_title('BVRITH Bus Network - Complete Transit System Map', fontsize=36, fontweight='bold', 
            color='#2c1810', pad=60)
ax.grid(True, alpha=0.1, linestyle='-', linewidth=0.5, color='#8b4513')
ax.set_aspect('equal')
ax.axis('off')

plt.tight_layout()
plt.savefig('bvrith_complete_network.png', dpi=300, bbox_inches='tight', facecolor='#f2ede4')
plt.show()

print("Complete Network Map Generated!")
print(f"Total stations: {G.number_of_nodes()}")
print(f"Total routes: {len(routes)}")
for route_num, stops in routes.items():
    print(f"Route {route_num}: {len(stops)} stations")
