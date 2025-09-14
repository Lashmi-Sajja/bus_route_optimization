import streamlit as st
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import json
import os

def load_solution_data():
    """Loads the optimal routes and original stops data."""
    solution_path = os.path.join(os.path.dirname(__file__), '..', 'output', 'optimal_routes.json')
    stops_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'input', 'stops.csv')

    with open(solution_path, 'r') as f:
        solution_data = json.load(f)
    
    stops_df = pd.read_csv(stops_path)
    
    return solution_data, stops_df

def visualize_routes(solution_data, stops_df):
    """Creates and displays the route graph using NetworkX."""
    
    st.header("Optimal Route Visualization")

    G = nx.Graph() 
    
    node_names = stops_df['stop_name'].tolist()
    
    # Use a fixed layout for consistency
    pos = nx.spring_layout(node_names, seed=42)

    # Add nodes to the graph
    for stop_name in node_names:
        G.add_node(stop_name, pos=pos[stop_name])

    fig, ax = plt.subplots(figsize=(16, 12))
    
    # Draw nodes and labels
    nx.draw_networkx_nodes(G, pos, ax=ax, node_size=400, node_color='#ADD8E6')
    labels = {name: f"{name}\n({stops_df[stops_df['stop_name'] == name]['student_demand'].iloc[0]})" for name in node_names}
    nx.draw_networkx_labels(G, pos, labels=labels, ax=ax, font_size=7)

    # Define colors for different bus routes
    colors = ['#FF5733', '#33C1FF', '#33FF57', '#F1C40F', '#9B59B6', '#E74C3C']
    
    # Draw edges for each route
    for i, (bus_id, route_info) in enumerate(solution_data['routes'].items()):
        route_stops = [stop['stop_name'] for stop in route_info['stops']]
        edge_color = colors[i % len(colors)]
        
        # Create a subgraph for this route to draw edges
        route_graph = nx.path_graph(route_stops)
        nx.draw_networkx_edges(
            route_graph,
            pos,
            ax=ax,
            edge_color=edge_color,
            width=2.5,
            alpha=0.8,
            label=f'{bus_id}'
        )

    ax.set_title("Optimized Bus Routes", fontsize=20)
    st.pyplot(fig)


def main():
    """Main function to run the Streamlit app."""
    st.set_page_config(page_title="MILP Solver Visualization", layout="wide")
    st.title("Bus Route Optimization - MILP Solution")

    try:
        solution_data, stops_df = load_solution_data()
        
        # Updated to use new JSON structure
        objective_value = solution_data.get('total_objective_minutes', solution_data.get('objective_value_minutes', 'Unknown'))
        st.success(f"Successfully loaded solution! Objective Value: **{objective_value} minutes**")
        
        visualize_routes(solution_data, stops_df)
        
        with st.expander("View Detailed Route Data (JSON)"):
            st.json(solution_data['routes'])

    except FileNotFoundError:
        st.error("The `optimal_routes.json` file was not found. Please run the `main_solver.py` script first to generate the solution.")
    except Exception as e:
        st.error(f"An error occurred: {e}")


if __name__ == '__main__':
    main()
