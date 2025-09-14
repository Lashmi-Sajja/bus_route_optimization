import networkx as nx
import matplotlib.pyplot as plt

# Route 11 and Route 12 stops
route_11 = [
    "GANESH NAGAR (CHINTAL)", "CHINTAL", "QUTHBULLAPUR X ROAD", 
    "SHAPUR(WATERTANK)", "USHA MULLAPUDI ARCH", "agra sweets gajularamaram", 
    "GAJULARAMARAM", "DEVENDRA NAGAR", "LEVEN PHARMACY(pragathi ngr)", 
    "chef bakers(pragathi nagar)", "kakatiya hills", "elephant circle", 
    "3 Monkeys circle (pragathi nagar)", "PRAGATI NAGAR", "samsung showroom", 
    "Bharat petrolbunk(pragathi Ngr)", "HMT Hills", "nizampet", "COLLEGE CAMPUS"
]

route_12 = [
    "MALKAJGIRI", "Anutex", "Vani nagar", "ANANDBHAG", "Krupa complex", 
    "VINAYAK NAGAR (NEREDMET)", "NEREDMET OLD POLICE STN", "Neredmet X Roads", 
    "TIRUMALGIRI", "Surya Temple Road", "Balanagar (Ferozguda)", 
    "Y JUNCTION & KUKATPALLY METRO", "Montessori School", "HUDA Park", 
    "USHA MULLAPUDI ARCH", "JNTU", "NIZAMPET X ROAD", "COLLEGE CAMPUS"
]

# Create graph
G = nx.Graph()

# Add edges
G.add_edges_from([(route_11[i], route_11[i+1]) for i in range(len(route_11)-1)], color='red')
G.add_edges_from([(route_12[i], route_12[i+1]) for i in range(len(route_12)-1)], color='blue')

# Assign manual positions for tube-style map
pos = {}
x_gap = 1
y_gap = 1
# Route 11 vertical line on left
for i, stop in enumerate(route_11):
    pos[stop] = (0, -i*y_gap)

# Route 12 vertical line slightly to the right
for i, stop in enumerate(route_12):
    if stop not in pos:  # avoid overriding shared stops
        pos[stop] = (2*x_gap, -i*y_gap)
    else:
        # shift slightly for visibility if shared stop
        pos[stop] = (1*x_gap, pos[stop][1])

# Draw the network
edge_colors = [G[u][v]['color'] for u,v in G.edges()]
plt.figure(figsize=(15,12))
nx.draw(G, pos, with_labels=True, node_size=800, node_color='white', font_size=9, edge_color=edge_colors, width=3)
plt.title("Tube Map: Route 11 (Red) & Route 12 (Blue)", fontsize=16)
plt.show()
