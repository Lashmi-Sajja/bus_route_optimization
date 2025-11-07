import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# Updated bus route 1 stops ordered geographically
bus1_stops = [
    "LANGAR HOUSE", "Upperpally Pillar no 175", "Suncity", "KALIMANDIR", "GACHIBOWLI", "CHIREC", "KOTHAGUDA X ROAD",
    "KONDAPUR", "KONDAPUR -RTO", "ALLWYN COLONY X ROAD", "MIYAPUR", "MIYAPUR X ROAD", "CALAVARY TEMPLE",
    "HYDERNAGAR", "BHASHYAM SCHOOL", "HAFEEZPET", "COLLEGE CAMPUS"
]

# Updated bus route 2 stops ordered geographically
bus2_stops = [
    "Sangareddy", "SANGAREDDY X ROAD", "Dmart", "cococola", "PATANCHERU", "MUTHANGI", "BEERAMGUDA", "ASHOK NAGAR",
    "MIYAPUR ALLWYN COLONY 'X' ROAD", "MIYAPUR", "JP NAGAR", "MIYAPUR BUS DEPOT", "COLLEGE CAMPUS"
]

G = nx.Graph()

# Add nodes with line info
for stop in bus1_stops:
    G.add_node(stop, line='Bus 1')
for stop in bus2_stops:
    if G.has_node(stop):
        G.nodes[stop]['line'] = 'Bus 1 & Bus 2'
    else:
        G.add_node(stop, line='Bus 2')

# Add edges for consecutive stops in bus1
for i in range(len(bus1_stops) - 1):
    G.add_edge(bus1_stops[i], bus1_stops[i + 1], line='Bus 1')

# Add edges for consecutive stops in bus2
for i in range(len(bus2_stops) - 1):
    G.add_edge(bus2_stops[i], bus2_stops[i + 1], line='Bus 2')

# Node colors by bus line
node_colors = []
for node in G.nodes():
    if G.nodes[node]['line'] == 'Bus 1':
        node_colors.append('blue')
    elif G.nodes[node]['line'] == 'Bus 2':
        node_colors.append('red')
    else:
        node_colors.append('orange')

# Edge colors by bus route
edge_colors = []
for u, v in G.edges():
    if G[u][v]['line'] == 'Bus 1':
        edge_colors.append('blue')
    else:
        edge_colors.append('red')

# Positions for bus1 (y=1)
bus1_x = list(range(len(bus1_stops)))
bus1_y = [1] * len(bus1_stops)

# Positions for bus2 (y=0)
bus2_x = list(range(len(bus2_stops)))
bus2_y = [0] * len(bus2_stops)

pos = {}
for i, stop in enumerate(bus1_stops):
    pos[stop] = (bus1_x[i], bus1_y[i])
for i, stop in enumerate(bus2_stops):
    pos[stop] = (bus2_x[i], bus2_y[i])

# Adjust position of shared nodes to the middle (y=0.5)
shared_stops = [stop for stop in bus1_stops if stop in bus2_stops]
for stop in shared_stops:
    idx1 = bus1_stops.index(stop)
    idx2 = bus2_stops.index(stop)
    new_x = (bus1_x[idx1] + bus2_x[idx2]) / 2
    pos[stop] = (new_x, 0.5)

plt.figure(figsize=(16, 6))
nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=500)
nx.draw_networkx_edges(G, pos, edge_color=edge_colors, width=4)

# Label position offset below nodes
label_pos = {node: (x, y - 0.4) for node, (x, y) in pos.items()}

nx.draw_networkx_labels(G, label_pos, font_size=5, font_weight='bold')

bus1_patch = mpatches.Patch(color='blue', label='Route 1 (Blue Line)')
bus2_patch = mpatches.Patch(color='red', label='Route 2 (Red Line)')
shared_patch = mpatches.Patch(color='orange', label='Shared Stops')
plt.legend(handles=[bus1_patch, bus2_patch, shared_patch], loc='upper right')
plt.title("Optimized Bus Network - Metro Style\nRoutes 1 & 2 | NetworkX Visualization")
plt.axis('off')

# Save the plot instead of showing
plt.savefig('metro_network_routes.png', dpi=300, bbox_inches='tight', facecolor='white')
print("✅ Metro visualization saved as: metro_network_routes.png")
plt.close()
