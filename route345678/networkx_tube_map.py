import networkx as nx
import matplotlib.pyplot as plt
import json
import math

# Load all route data
routes = {}

# Route 3
with open('route_data_3.json', 'r') as f:
    routes[3] = json.load(f)['routes']['route_3']['stops']

# Route 4  
with open('route_data_4.json', 'r') as f:
    routes[4] = json.load(f)['routes']['route_4']['stops']

# Route 5
with open('route_data_6.json', 'r') as f:
    routes[5] = json.load(f)['routes']['route_8']['stops']

# Route 6
with open('route_data_5.json', 'r') as f:
    routes[6] = json.load(f)['routes']['route_7']['stops']

# Add Route 7 and 8 from the React components (extract from the data)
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

# Create NetworkX graph
G = nx.Graph()

# Route colors - 6 distinct colors
colors = {
    3: '#FF6B6B',  # Red
    4: '#4ECDC4',  # Teal  
    5: '#45B7D1',  # Blue
    6: '#96CEB4',  # Green
    7: '#FECA57',  # Yellow
    8: '#FF9FF3'   # Pink
}

# Hub node
hub = "COLLEGE CAMPUS"
G.add_node(hub, route='HUB')

# Add routes to graph
for route_num, stops in routes.items():
    for i, stop in enumerate(stops):
        if stop != hub:
            G.add_node(stop, route=route_num)
        
        # Connect each stop to the next in sequence
        if i < len(stops) - 1:
            next_stop = stops[i + 1]
            if stop == hub:
                # Hub connects to first real stop of each route
                G.add_edge(hub, next_stop, route=route_num, color=colors[route_num])
            elif next_stop == hub:
                # Last stop connects back to hub
                G.add_edge(stop, hub, route=route_num, color=colors[route_num])
            else:
                # Regular stop-to-stop connection
                G.add_edge(stop, next_stop, route=route_num, color=colors[route_num])

# Create radial layout with hub at center
pos = {}
pos[hub] = (0, 0)

# Position nodes in 6 directions from hub
for route_num, stops in routes.items():
    base_angle = (route_num - 3) * (2 * math.pi / 6)  # 6 routes evenly spaced
    
    for i, stop in enumerate(stops):
        if stop != hub:
            distance = (i + 1) * 1.5
            angle = base_angle + (i * 0.05)  # Slight curve
            
            x = distance * math.cos(angle)
            y = distance * math.sin(angle)
            pos[stop] = (x, y)

# Create visualization
plt.figure(figsize=(24, 20))
plt.title("BVRITH Bus Network - All 6 Routes Connected via Central Hub", 
          fontsize=24, fontweight='bold', pad=30)

# Draw edges by route
for route_num in routes.keys():
    route_edges = [(u, v) for u, v, d in G.edges(data=True) if d['route'] == route_num]
    nx.draw_networkx_edges(G, pos, edgelist=route_edges, 
                          edge_color=colors[route_num], width=5, alpha=0.8)

# Draw nodes
node_colors = []
node_sizes = []
for node in G.nodes():
    if node == hub:
        node_colors.append('#2C3E50')
        node_sizes.append(1200)
    else:
        node_route = G.nodes[node]['route']
        node_colors.append(colors[node_route])
        node_sizes.append(400)

nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=node_sizes, alpha=0.9)

# Draw labels
labels = {}
for node in G.nodes():
    if node == hub:
        labels[node] = "BVRITH\nHUB"
    else:
        name = node.replace("COLLEGE CAMPUS", "").strip()
        if len(name) > 12:
            words = name.split()
            if len(words) > 1:
                labels[node] = f"{words[0]}\n{' '.join(words[1:])}"[:20]
            else:
                labels[node] = name[:12]
        else:
            labels[node] = name

nx.draw_networkx_labels(G, pos, labels, font_size=9, font_weight='bold')

# Enhanced legend
legend_elements = []
for route_num in sorted(routes.keys()):
    legend_elements.append(plt.Line2D([0], [0], color=colors[route_num], 
                                     lw=6, label=f'Route {route_num} ({len(routes[route_num])} stops)'))

legend_elements.append(plt.Line2D([0], [0], marker='o', color='w', 
                                 markerfacecolor='#2C3E50', markersize=20, 
                                 label='BVRITH Central Hub'))

plt.legend(handles=legend_elements, loc='upper left', fontsize=14, 
          bbox_to_anchor=(0.02, 0.98))

# Network statistics
total_stops = sum(len(stops) for stops in routes.values()) - 6  # Subtract hub duplicates
stats_text = f"Network Overview:\n"
stats_text += f"• Total Routes: 6\n"
stats_text += f"• Total Unique Stops: {G.number_of_nodes()}\n"
stats_text += f"• Hub Connections: {G.degree(hub)}\n"
stats_text += f"• Total Network Edges: {G.number_of_edges()}"

plt.text(0.98, 0.98, stats_text, transform=plt.gca().transAxes, fontsize=12,
         verticalalignment='top', horizontalalignment='right',
         bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))

plt.axis('off')
plt.tight_layout()
plt.savefig('bvrith_complete_tube_map.png', dpi=300, bbox_inches='tight')
plt.show()

print("BVRITH Bus Network Summary:")
print(f"Routes: {list(routes.keys())}")
print(f"Total nodes: {G.number_of_nodes()}")
print(f"Hub degree: {G.degree(hub)}")
for route_num, stops in routes.items():
    print(f"Route {route_num}: {len(stops)} stops")
