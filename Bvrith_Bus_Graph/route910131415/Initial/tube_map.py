import networkx as nx
import matplotlib.pyplot as plt

# Create graph
G = nx.Graph()

# Route data
routes = {
    9: ['COLLEGE CAMPUS', 'Y JUNCTION & KUKATPALLY METRO', 'KUKATPALLY', 'MOOSAPET SIGNAL', 'ERRAGADDA', 'ESI', 'YOUSUF GUDA CHECKPOST', 'KRISHNA NAGAR', 'JUBLI HILLS CHECK POST', 'Banjara hills (Road no:12)', 'MEHADIPATNAM'],
    10: ['COLLEGE CAMPUS', 'JNTU', 'ERRAGADDA', 'SR NAGAR', 'AMEERPET', 'PUNJAGUTTA', 'NARAYANAGUDA', 'RTC X ROAD', 'RAMNAGAR', 'SHIVAM ROAD', 'RAMANTHAAPUR', 'UPPAL depot'],
    13: ['COLLEGE CAMPUS', 'KPHB TEMPLE BUSSTOP', 'LODHA APARTMENT', 'MOOSAPET SIGNAL', 'RAINBOW VISTAS', 'ERRAGADDA', 'MOTI NAGAR', 'BORABANDA', 'KALYAN NAGAR', 'REHMATH NAGAR'],
    14: ['COLLEGE CAMPUS', 'NIZAMPET X ROAD', 'JNTU', 'MIYAPUR BUS DEPOT', 'KS BAKERS', 'BACHUPALLY', 'COCOLA (Coca-Cola)', 'JP NAGAR', 'MIYAPUR ALLYWYN X ROAD', 'MADINAGUDA (Deepthisrinagar)', 'MADINAGUDA (Mythrinagar)', 'MADINAGUDA (MYHOME)', 'HAFEEZPET', 'KONDAPUR -RTO', 'KONDAPUR', 'KOTHAGUDA X ROAD', 'SRIRAMNAGAR HOSPITAL', 'CHIREC', 'CHITTARAMMA TEMPLE', 'HCU DEPOT', 'GACHIBOWLI', 'NARSINGI', 'MASIDBANDA', 'MANIKONDA', 'DARGA'],
    15: ['COLLEGE CAMPUS', 'GSM Mall (Madinaguda)', 'Bajaj Electronics (Chandanagar)', 'Lingampally (BHEL GATE)', 'LINGAMPALLY(vijetha)', 'Ratnadeep (Beeramguda)', 'Vijetha (Beeramguda)', 'Boskin and Robins (Beeramguda)', 'Trends (Beeramguda)', 'Navya Colony Road (Beeramguda)', 'BHEL Metro Enclave (Beeramguda)', 'BHEL (LIG)', 'BHEL MIG', 'R C PURAM', 'BEERAMMAGUDA']
}

# Colors for each route
colors = {9: 'red', 10: 'blue', 13: 'green', 14: 'orange', 15: 'purple'}

# Add edges for each route
edge_colors = []
for route_num, stops in routes.items():
    for i in range(len(stops) - 1):
        G.add_edge(stops[i], stops[i + 1], route=route_num)
        edge_colors.append(colors[route_num])

# Create layout with COLLEGE CAMPUS at center
pos = nx.spring_layout(G, k=3, iterations=50)
pos['COLLEGE CAMPUS'] = (0, 0)  # Center the hub

# Plot
plt.figure(figsize=(20, 15))
nx.draw_networkx_nodes(G, pos, node_color='lightblue', node_size=300)
nx.draw_networkx_edges(G, pos, edge_color=edge_colors, width=2)
nx.draw_networkx_labels(G, pos, font_size=8, font_weight='bold')

# Add legend
for route_num, color in colors.items():
    plt.plot([], [], color=color, linewidth=3, label=f'Route {route_num}')
plt.legend(loc='upper right')

plt.title('Tube Map - All Routes Connected via COLLEGE CAMPUS Hub', fontsize=16)
plt.axis('off')
plt.tight_layout()
plt.savefig('/home/ubuntu/Unique stops/tube_map.png', dpi=300, bbox_inches='tight')
plt.show()

print("Tube map created successfully!")
print(f"Total nodes: {G.number_of_nodes()}")
print(f"Total edges: {G.number_of_edges()}")
