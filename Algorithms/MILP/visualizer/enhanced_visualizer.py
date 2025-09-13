import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import json
import os
import numpy as np

def load_solution_data():
    """Loads the optimal routes and original stops data."""
    solution_path = os.path.join(os.path.dirname(__file__), '..', 'output', 'optimal_routes.json')
    stops_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'input', 'stops.csv')
    time_matrix_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'input', 'time_matrix.csv')

    with open(solution_path, 'r') as f:
        solution_data = json.load(f)
    
    stops_df = pd.read_csv(stops_path)
    time_matrix_df = pd.read_csv(time_matrix_path, index_col=0)
    
    return solution_data, stops_df, time_matrix_df

def create_synthetic_coordinates(stops_df):
    """Create synthetic coordinates for stops based on their relationships."""
    np.random.seed(42)  # For consistent positioning
    
    # Create a more structured layout
    coords = {}
    depot_name = "COLLEGE CAMPUS"
    
    # Place depot at center
    coords[depot_name] = (0, 0)
    
    # Group stops by route patterns and create clusters
    other_stops = [stop for stop in stops_df['stop_name'] if stop != depot_name]
    n_stops = len(other_stops)
    
    # Create circular arrangement with some randomness
    for i, stop in enumerate(other_stops):
        angle = 2 * np.pi * i / n_stops
        radius = 3 + np.random.normal(0, 0.5)  # Add some variation
        x = radius * np.cos(angle) + np.random.normal(0, 0.3)
        y = radius * np.sin(angle) + np.random.normal(0, 0.3)
        coords[stop] = (x, y)
    
    return coords

def create_route_visualization(solution_data, stops_df, coords):
    """Create interactive route visualization using Plotly."""
    
    fig = go.Figure()
    
    # Colors for different routes
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
    
    # Add stops as scatter points
    stop_names = list(coords.keys())
    x_coords = [coords[stop][0] for stop in stop_names]
    y_coords = [coords[stop][1] for stop in stop_names]
    
    # Get student demands for hover info
    demands = []
    for stop in stop_names:
        demand = stops_df[stops_df['stop_name'] == stop]['student_demand'].iloc[0]
        demands.append(demand)
    
    # Add depot with special marker
    depot_idx = stop_names.index("COLLEGE CAMPUS")
    fig.add_trace(go.Scatter(
        x=[x_coords[depot_idx]], 
        y=[y_coords[depot_idx]],
        mode='markers+text',
        marker=dict(size=20, color='red', symbol='star'),
        text=["DEPOT"],
        textposition="top center",
        name="Depot",
        hovertemplate="<b>%{text}</b><br>Students: %{customdata}<extra></extra>",
        customdata=[demands[depot_idx]]
    ))
    
    # Add other stops
    other_indices = [i for i in range(len(stop_names)) if i != depot_idx]
    fig.add_trace(go.Scatter(
        x=[x_coords[i] for i in other_indices],
        y=[y_coords[i] for i in other_indices],
        mode='markers+text',
        marker=dict(size=12, color='lightblue', line=dict(width=2, color='darkblue')),
        text=[stop_names[i].replace(' ', '<br>') for i in other_indices],
        textposition="top center",
        name="Stops",
        hovertemplate="<b>%{text}</b><br>Students: %{customdata}<extra></extra>",
        customdata=[demands[i] for i in other_indices]
    ))
    
    # Add routes
    for i, (bus_id, route_info) in enumerate(solution_data['routes'].items()):
        route_stops = [stop['stop_name'] for stop in route_info['stops']]
        color = colors[i % len(colors)]
        
        # Create route path
        route_x = [coords[stop][0] for stop in route_stops]
        route_y = [coords[stop][1] for stop in route_stops]
        
        fig.add_trace(go.Scatter(
            x=route_x,
            y=route_y,
            mode='lines+markers',
            line=dict(color=color, width=4),
            marker=dict(size=8, color=color),
            name=f"{bus_id.replace('_', ' ').title()} ({route_info['total_time_minutes']}min)",
            hovertemplate="<b>%{text}</b><br>Route: " + bus_id + "<extra></extra>",
            text=route_stops
        ))
    
    fig.update_layout(
        title="Bus Route Optimization - Interactive Visualization",
        xaxis_title="X Coordinate",
        yaxis_title="Y Coordinate",
        showlegend=True,
        hovermode='closest',
        width=1000,
        height=700
    )
    
    return fig

def create_metrics_dashboard(solution_data, stops_df):
    """Create metrics dashboard with key performance indicators."""
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Time", f"{solution_data['total_objective_minutes']} min")
    
    with col2:
        total_students = sum([route['total_load'] for route in solution_data['routes'].values()])
        st.metric("Total Students", total_students)
    
    with col3:
        num_routes = len(solution_data['routes'])
        st.metric("Active Buses", num_routes)
    
    with col4:
        avg_time = solution_data['total_objective_minutes'] / num_routes
        st.metric("Avg Route Time", f"{avg_time:.1f} min")

def create_route_comparison_chart(solution_data):
    """Create bar chart comparing route metrics."""
    
    route_data = []
    for bus_id, route_info in solution_data['routes'].items():
        route_data.append({
            'Bus': bus_id.replace('_', ' ').title(),
            'Time (min)': route_info['total_time_minutes'],
            'Students': route_info['total_load'],
            'Stops': len(route_info['stops']) - 1,  # Exclude depot
            'Efficiency': route_info['total_load'] / route_info['total_time_minutes']
        })
    
    df = pd.DataFrame(route_data)
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_time = px.bar(df, x='Bus', y='Time (min)', 
                         title="Route Duration Comparison",
                         color='Time (min)', color_continuous_scale='Viridis')
        st.plotly_chart(fig_time, use_container_width=True)
    
    with col2:
        fig_load = px.bar(df, x='Bus', y='Students', 
                         title="Student Load Comparison",
                         color='Students', color_continuous_scale='Plasma')
        st.plotly_chart(fig_load, use_container_width=True)
    
    # Efficiency chart
    fig_eff = px.bar(df, x='Bus', y='Efficiency', 
                     title="Route Efficiency (Students per Minute)",
                     color='Efficiency', color_continuous_scale='RdYlGn')
    st.plotly_chart(fig_eff, use_container_width=True)
    
    return df

def create_detailed_route_table(solution_data):
    """Create detailed route information table."""
    
    st.subheader("Detailed Route Information")
    
    for bus_id, route_info in solution_data['routes'].items():
        with st.expander(f"{bus_id.replace('_', ' ').title()} - {route_info['total_time_minutes']} minutes"):
            route_df = pd.DataFrame(route_info['stops'])
            route_df['Students Picked Up'] = route_df['load_at_stop'].diff().fillna(0).astype(int)
            route_df = route_df[['stop_name', 'Students Picked Up', 'load_at_stop']]
            route_df.columns = ['Stop Name', 'Students Picked Up', 'Cumulative Load']
            st.dataframe(route_df, use_container_width=True)

def main():
    """Main function to run the enhanced Streamlit app."""
    st.set_page_config(page_title="Enhanced MILP Visualizer", layout="wide")
    
    st.title("🚌 Bus Route Optimization - Enhanced Visualization")
    st.markdown("Interactive visualization of MILP-optimized bus routes with detailed analytics")
    
    try:
        solution_data, stops_df, time_matrix_df = load_solution_data()
        
        # Create synthetic coordinates
        coords = create_synthetic_coordinates(stops_df)
        
        # Metrics Dashboard
        st.header("📊 Performance Metrics")
        create_metrics_dashboard(solution_data, stops_df)
        
        # Main Visualization
        st.header("🗺️ Route Visualization")
        fig = create_route_visualization(solution_data, stops_df, coords)
        st.plotly_chart(fig, use_container_width=True)
        
        # Route Comparison
        st.header("📈 Route Analysis")
        route_df = create_route_comparison_chart(solution_data)
        
        # Detailed Tables
        create_detailed_route_table(solution_data)
        
        # Raw Data
        with st.expander("📋 Raw Solution Data"):
            st.json(solution_data)
            
    except FileNotFoundError as e:
        st.error(f"Data file not found: {e}")
        st.info("Please run the MILP solver first to generate the solution data.")
    except Exception as e:
        st.error(f"An error occurred: {e}")

if __name__ == '__main__':
    main()
