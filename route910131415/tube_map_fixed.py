import networkx as nx
import matplotlib.pyplot as plt
import numpy as np

# Create graph
G = nx.Graph()

# Route data (replacing COLLEGE CAMPUS with BVRITH)
routes = {
    9: ['BVRITH', 'Y JUNCTION & KUKATPALLY METRO', 'KUKATPALLY', 'MOOSAPET SIGNAL', 'ERRAGADDA', 'ESI', 'YOUSUF GUDA CHECKPOST', 'KRISHNA NAGAR', 'JUBLI HILLS CHECK POST', 'Banjara hills (Road no:12)', 'MEHADIPATNAM'],
    10: ['BVRITH', 'JNTU', 'ERRAGADDA', 'SR NAGAR', 'AMEERPET', 'PUNJAGUTTA', 'NARAYANAGUDA', 'RTC X ROAD', 'RAMNAGAR', 'SHIVAM ROAD', 'RAMANTHAAPUR', 'UPPAL depot'],
    13: ['BVRITH', 'KPHB TEMPLE BUSSTOP', 'LODHA APARTMENT', 'MOOSAPET SIGNAL', 'RAINBOW VISTAS', 'ERRAGADDA', 'MOTI NAGAR', 'BORABANDA', 'KALYAN NAGAR', 'REHMATH NAGAR'],
    14: ['BVRITH', 'NIZAMPET X ROAD', 'JNTU', 'MIYAPUR BUS DEPOT', 'KS BAKERS', 'BACHUPALLY', 'COCOLA (Coca-Cola)', 'JP NAGAR', 'MIYAPUR ALLYWYN X ROAD', 'MADINAGUDA (Deepthisrinagar)', 'MADINAGUDA (Mythrinagar)', 'MADINAGUDA (MYHOME)', 'HAFEEZPET', 'KONDAPUR -RTO', 'KONDAPUR', 'KOTHAGUDA X ROAD', 'SRIRAMNAGAR HOSPITAL', 'CHIREC', 'CHITTARAMMA TEMPLE', 'HCU DEPOT', 'GACHIBOWLI', 'NARSINGI', 'MASIDBANDA', 'MANIKONDA', 'DARGA'],
    15: ['BVRITH', 'GSM Mall (Madinaguda)', 'Bajaj Electronics (Chandanagar)', 'Lingampally (BHEL GATE)', 'LINGAMPALLY(vijetha)', 'Ratnadeep (Beeramguda)', 'Vijetha (Beeramguda)', 'Boskin and Robins (Beeramguda)', 'Trends (Beeramguda)', 'Navya Colony Road (Beeramguda)', 'BHEL Metro Enclave (Beeramguda)', 'BHEL (LIG)', 'BHEL MIG', 'R C PURAM', 'BEERAMMAGUDA']
}

colors = {9: 'red', 10: 'blue', 13: 'green', 14: 'orange', 15: 'purple'}

# Create manual positions for straight-curvy lines
pos = {}
pos['BVRITH'] = (0, 0)  # Central hub

# Position each route in different directions from center
angles = [0, 72, 144, 216, 288]  # 5 routes at 72-degree intervals

for i, (route_num, stops) in enumerate(routes.items()):
    angle = np.radians(angles[i])
    
    for j, stop in enumerate(stops):
        if stop == 'BVRITH':
            continue
        
        # Create slight curve by adding small perpendicular offset
        base_x = (j) * np.cos(angle)
        base_y = (j) * np.sin(angle)
        
        # Add slight curve
        perp_x = -np.sin(angle) * 0.3 * np.sin(j * 0.5)
        perp_y = np.cos(angle) * 0.3 * np.sin(j * 0.5)
        
        pos[stop] = (base_x + perp_x, base_y + perp_y)

# Add edges only within each route (no cross-connections)
for route_num, stops in routes.items():
    for i in range(len(stops) - 1):
        G.add_edge(stops[i], stops[i + 1], route=route_num)

# Plot
plt.figure(figsize=(16, 16))

# Draw each route separately with its color
for route_num, stops in routes.items():
    route_edges = [(stops[i], stops[i + 1]) for i in range(len(stops) - 1)]
    nx.draw_networkx_edges(G, pos, edgelist=route_edges, edge_color=colors[route_num], width=3)

# Draw nodes
nx.draw_networkx_nodes(G, pos, node_color='white', node_size=200, edgecolors='black')

# Highlight BVRITH hub
nx.draw_networkx_nodes(G, pos, nodelist=['BVRITH'], node_color='gold', node_size=500, edgecolors='black')

# Add labels
nx.draw_networkx_labels(G, pos, font_size=7, font_weight='bold')

# Legend
for route_num, color in colors.items():
    plt.plot([], [], color=color, linewidth=3, label=f'Route {route_num}')
plt.legend(loc='upper right', fontsize=12)

plt.title('Tube Map - Routes Connected via BVRITH Hub', fontsize=16, fontweight='bold')
plt.axis('off')
plt.tight_layout()
plt.savefig('/home/ubuntu/Unique stops/tube_map_fixed.png', dpi=300, bbox_inches='tight')
plt.show()

print("Fixed tube map created!")
print(f"Hub: BVRITH")
print(f"Routes: {list(routes.keys())}")
