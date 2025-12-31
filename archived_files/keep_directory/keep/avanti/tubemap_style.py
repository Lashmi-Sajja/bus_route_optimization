import networkx as nx
import matplotlib.pyplot as plt
import numpy as np

# Route 11 stops
route_11 = [
    "GANESH NAGAR (CHINTAL)", "CHINTAL", "QUTHBULLAPUR X ROAD", 
    "SHAPUR(WATERTANK)", "USHA MULLAPUDI ARCH", "agra sweets gajularamaram", 
    "GAJULARAMARAM", "DEVENDRA NAGAR", "LEVEN PHARMACY(pragathi ngr)", 
    "chef bakers(pragathi nagar)", "kakatiya hills", "elephant circle", 
    "3 Monkeys circle (pragathi nagar)", "PRAGATI NAGAR", "samsung showroom", 
    "Bharat petrolbunk(pragathi Ngr)", "HMT Hills", "nizampet", "COLLEGE CAMPUS"
]

# Route 12 stops
route_12 = [
    "MALKAJGIRI", "Anutex", "Vani nagar", "ANANDBHAG", "Krupa complex", 
    "VINAYAK NAGAR (NEREDMET)", "NEREDMET OLD POLICE STN", "Neredmet X Roads", 
    "TIRUMALGIRI", "Surya Temple Road", "Balanagar (Ferozguda)", 
    "Y JUNCTION & KUKATPALLY METRO", "Montessori School", "HUDA Park", 
    "USHA MULLAPUDI ARCH", "JNTU", "NIZAMPET X ROAD", "COLLEGE CAMPUS"
]

# Create tube map
plt.figure(figsize=(20, 12))
plt.style.use('dark_background')

# Manual positioning for tube map style
pos = {}

# Route 11 - Horizontal line with slight curves
for i, stop in enumerate(route_11):
    x = i * 1.2
    y = 2 + 0.3 * np.sin(i * 0.5)  # Slight curve
    pos[stop] = (x, y)

# Route 12 - Diagonal line
for i, stop in enumerate(route_12):
    if stop not in pos:  # Don't overwrite shared stops
        x = i * 0.8 + 2
        y = -2 + i * 0.4
        pos[stop] = (x, y)

# Create graph
G = nx.Graph()

# Add Route 11 edges
for i in range(len(route_11)-1):
    G.add_edge(route_11[i], route_11[i+1], route='11', color='#E32017')

# Add Route 12 edges  
for i in range(len(route_12)-1):
    G.add_edge(route_12[i], route_12[i+1], route='12', color='#0019A8')

# Draw Route 11 (Red line)
route_11_edges = [(u,v) for u,v in G.edges() if G[u][v].get('route') == '11']
nx.draw_networkx_edges(G, pos, edgelist=route_11_edges, edge_color='#E32017', width=8)

# Draw Route 12 (Blue line)
route_12_edges = [(u,v) for u,v in G.edges() if G[u][v].get('route') == '12']
nx.draw_networkx_edges(G, pos, edgelist=route_12_edges, edge_color='#0019A8', width=8)

# Find shared stations
shared_stops = set(route_11) & set(route_12)
route_11_only = set(route_11) - shared_stops
route_12_only = set(route_12) - shared_stops

# Draw stations
nx.draw_networkx_nodes(G, pos, nodelist=list(route_11_only), node_color='#E32017', 
                      node_size=400, edgecolors='white', linewidths=2)
nx.draw_networkx_nodes(G, pos, nodelist=list(route_12_only), node_color='#0019A8', 
                      node_size=400, edgecolors='white', linewidths=2)
nx.draw_networkx_nodes(G, pos, nodelist=list(shared_stops), node_color='white', 
                      node_size=600, edgecolors='black', linewidths=3)

# Add station labels
labels = {}
for stop in G.nodes():
    # Shorten long names
    short_name = stop.replace('(pragathi nagar)', '').replace('(pragathi ngr)', '').replace('(CHINTAL)', '')
    if len(short_name) > 20:
        short_name = short_name[:17] + '...'
    labels[stop] = short_name

nx.draw_networkx_labels(G, pos, labels, font_size=8, font_color='white', font_weight='bold')

# Title and styling
plt.title("BVRITH Bus Network - Tube Map Style\nRoute 11 (Red) & Route 12 (Blue)", 
          fontsize=24, color='white', fontweight='bold', pad=30)

# Add legend
legend_elements = [
    plt.Line2D([0], [0], color='#E32017', linewidth=8, label='Route 11'),
    plt.Line2D([0], [0], color='#0019A8', linewidth=8, label='Route 12'),
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='white', 
               markersize=15, label='Interchange Station', markeredgecolor='black', markeredgewidth=2)
]
plt.legend(handles=legend_elements, loc='upper right', fontsize=14, 
          facecolor='black', edgecolor='white')

# Add route info
info_text = f"Shared Stations: {len(shared_stops)}\nRoute 11 Stops: {len(route_11)}\nRoute 12 Stops: {len(route_12)}"
plt.text(0.02, 0.98, info_text, transform=plt.gca().transAxes, 
         fontsize=12, color='white', verticalalignment='top',
         bbox=dict(boxstyle='round', facecolor='black', alpha=0.8, edgecolor='white'))

plt.axis('off')
plt.tight_layout()
plt.savefig('bvrith_tubemap.png', dpi=300, bbox_inches='tight', facecolor='black')
plt.show()

print("🚇 Tube map created and saved as 'bvrith_tubemap.png'")
print(f"📊 Shared stations: {', '.join(shared_stops)}")
