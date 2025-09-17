import networkx as nx
import json
import os

def read_route_file(filename):
    with open(filename, 'r') as f:
        return [line.strip() for line in f.readlines() if line.strip()]

def create_tube_network():
    G = nx.Graph()
    routes = {}
    
    # Read all route files
    for i in [9, 10, 13, 14, 15]:
        filename = f"{i}_unique.txt"
        if os.path.exists(filename):
            stops = read_route_file(filename)
            routes[f"Route {i}"] = stops
            
            # Add nodes and edges
            for j, stop in enumerate(stops):
                G.add_node(stop)
                if j > 0:
                    G.add_edge(stops[j-1], stop, route=f"Route {i}")
    
    # Generate positions using spring layout
    pos = nx.spring_layout(G, k=3, iterations=50, seed=42)
    
    # Convert to format for HTML
    nodes = []
    links = []
    
    for node in G.nodes():
        node_routes = []
        for route, stops in routes.items():
            if node in stops:
                node_routes.append(route)
        
        nodes.append({
            'id': node,
            'name': node,
            'x': pos[node][0] * 800 + 400,
            'y': pos[node][1] * 600 + 300,
            'routes': node_routes,
            'isHub': node == 'COLLEGE CAMPUS'
        })
    
    for edge in G.edges(data=True):
        links.append({
            'source': edge[0],
            'target': edge[1],
            'route': edge[2]['route']
        })
    
    return {'nodes': nodes, 'links': links, 'routes': routes}

if __name__ == "__main__":
    network_data = create_tube_network()
    
    # Save data for HTML files
    with open('network_data.json', 'w') as f:
        json.dump(network_data, f, indent=2)
    
    print("Network data generated successfully!")
    print(f"Nodes: {len(network_data['nodes'])}")
    print(f"Links: {len(network_data['links'])}")
    print(f"Routes: {list(network_data['routes'].keys())}")
