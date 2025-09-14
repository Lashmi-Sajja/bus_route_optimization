import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Create graph
G = nx.Graph()

# Define metro lines with stations
lines = {
    'Red': ['Miyapur', 'Miyapur X Road', 'JNTU', 'KPHB', 'Kukatpally', 'Moosapet', 
            'Erragadda', 'SR Nagar', 'Ameerpet', 'Punjagutta', 'Khairatabad X Road', 
            'Lakdikapul', 'Assembly', 'Nampally', 'Malakpet', 'Dilsukhnagar', 'L.B. Nagar'],
    
    'Blue': ['Nagole', 'Uppal depot', 'Tarnaka', 'Moulali', 'Secunderabad', 'Paradise', 
             'Begumpet', 'Ameerpet', 'Yusufguda', 'Jubilee Hills Check Post', 'Hitech', 
             'Raidurg', 'Gachibowli'],
    
    'Green': ['Kompally', 'Jeedimetla', 'Balanagar', 'Bowenpally', 'Secunderabad West', 
              'Musheerabad', 'RTC X Road', 'Narayanaguda', 'Sultan Bazaar', 'MGBS'],
    
    'Orange': ['Beeramguda', 'BHEL (LIG)', 'Lingampally (BHEL Gate)', 'Chandanagar', 
               'Madinaguda (My Home)', 'Hafeezpet', 'Miyapur Allwyn Colony', 'Miyapur'],
    
    'Brown': ['Pragathi Nagar', 'Pragathi Nagar Kaman', 'Bharat Petrol Bunk', 'JNTU', 
              'KPHB 6th Phase', 'Kukatpally', 'Balanagar (IDPL)', 'Moosapet']
}

# Add edges for each line
for line, stations in lines.items():
    for i in range(len(stations) - 1):
        G.add_edge(stations[i], stations[i + 1], line=line)

# Define colors for each line
colors = {'Red': '#E32017', 'Blue': '#003688', 'Green': '#00782A', 
          'Orange': '#EE7C0E', 'Brown': '#B36305'}

# Create layout
pos = nx.spring_layout(G, k=3, iterations=50, seed=42)

# Create figure
fig, ax = plt.subplots(figsize=(16, 12))
ax.set_facecolor('#f8f8f8')

# Draw edges by line color
for line, color in colors.items():
    line_edges = [(u, v) for u, v, d in G.edges(data=True) if d['line'] == line]
    nx.draw_networkx_edges(G, pos, edgelist=line_edges, edge_color=color, 
                          width=4, alpha=0.8, ax=ax)

# Draw nodes
nx.draw_networkx_nodes(G, pos, node_color='white', node_size=300, 
                      edgecolors='black', linewidths=2, ax=ax)

# Add station labels
labels = {node: node.replace(' ', '\n') for node in G.nodes()}
nx.draw_networkx_labels(G, pos, labels, font_size=8, font_weight='bold', ax=ax)

# Add legend
legend_elements = [patches.Patch(color=color, label=f'{line} Line') 
                  for line, color in colors.items()]
ax.legend(handles=legend_elements, loc='upper right', fontsize=10)

ax.set_title('Hyderabad Metro Network Map', fontsize=20, fontweight='bold', pad=20)
ax.axis('off')
plt.tight_layout()
plt.savefig('/home/aps/bus_optimisation/metro_map.png', dpi=300, bbox_inches='tight')
plt.show()

# Print network statistics
print(f"Total stations: {G.number_of_nodes()}")
print(f"Total connections: {G.number_of_edges()}")
print(f"Interchange stations: {[node for node in G.nodes() if G.degree(node) > 2]}")
