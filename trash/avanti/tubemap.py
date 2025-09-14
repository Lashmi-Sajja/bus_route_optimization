import networkx as nx
import matplotlib.pyplot as plt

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

# Create a graph
G = nx.Graph()

# Add edges for Route 11 (red)
edges_11 = [(route_11[i], route_11[i+1]) for i in range(len(route_11)-1)]
G.add_edges_from(edges_11, color='red')

# Add edges for Route 12 (blue)
edges_12 = [(route_12[i], route_12[i+1]) for i in range(len(route_12)-1)]
G.add_edges_from(edges_12, color='blue')

# Get edge colors
colors = [G[u][v]['color'] for u,v in G.edges()]

# Draw the network
plt.figure(figsize=(15,10))
pos = nx.spring_layout(G, seed=42)  # Force-directed layout
nx.draw(G, pos, with_labels=True, node_size=1000, node_color='lightgrey', font_size=9, edge_color=colors, width=3)
plt.title("Tube Map: Route 11 (Red) & Route 12 (Blue)")
plt.show()
