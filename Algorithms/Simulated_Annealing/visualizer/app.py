import streamlit as st
import json
import networkx as nx
import matplotlib.pyplot as plt

st.set_page_config(layout="wide")
st.title("Simulated Annealing - Route Visualizer")

SOLUTION_FILE = 'Algorithms/Simulated_Annealing/output/sa_solution.json'
DATA_FILE = 'data_foundation/unified_bus_network.json'

def load_data(file_path):
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return None

solution_data = load_data(SOLUTION_FILE)
network_data = load_data(DATA_FILE)

if not solution_data or not network_data:
    st.error("Could not load solution or network data files. Run the solver first.")
else:
    st.header(f"Optimal Solution Found with Cost: {solution_data.get('solution_cost', 0):.2f}")

    # Create a graph
    G = nx.DiGraph()
    node_info = {node['node_id']: node for node in network_data['nodes']}
    
    for node_id, node in node_info.items():
        G.add_node(node_id, label=node['name'], demand=node['student_demand'])

    # Display routes
    st.subheader("Bus Routes")
    cols = st.columns(len(solution_data['routes']))
    colors = ['#FF5733', '#33C4FF', '#33FF57', '#F333FF', '#FFC300']

    for i, route_data in enumerate(solution_data['routes']):
        with cols[i]:
            st.markdown(f"**Bus {route_data['bus_id']}**")
            st.write(" -> ".join([node_info[stop_id]['name'] for stop_id in route_data['stops']]))
            nx.add_path(G, route_data['stops'], color=colors[i % len(colors)], weight=3)

    # Draw the graph
    pos = nx.spring_layout(G, seed=42)
    labels = nx.get_node_attributes(G, 'label')
    edge_colors = [G[u][v]['color'] for u, v in G.edges()]

    fig, ax = plt.subplots(figsize=(15, 10))
    nx.draw(G, pos, with_labels=False, node_size=200, node_color='skyblue', edge_color=edge_colors, width=2, ax=ax)
    nx.draw_networkx_labels(G, pos, labels, font_size=8, ax=ax)
    ax.set_title("Optimized Routes")
    st.pyplot(fig)
