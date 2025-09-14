import streamlit as st
import folium
from streamlit_folium import st_folium
import json
import pandas as pd
import os

# Synthetic coordinates for Hyderabad area (approximate)
STOP_COORDINATES = {
    "COLLEGE CAMPUS": [17.4065, 78.4772],  # Central location
    "BHASHYAM SCHOOL": [17.4100, 78.4800],
    "CALAVARY TEMPLE": [17.4200, 78.4600],
    "HAFEEZPET": [17.4300, 78.4500],
    "HYDERNAGAR": [17.4250, 78.4550],
    "KALIMANDIR": [17.4150, 78.4700],
    "KONDAPUR": [17.4400, 78.3600],
    "KONDAPUR -RTO": [17.4380, 78.3620],
    "KOTHAGUDA X ROAD": [17.4350, 78.3650],
    "MIYAPUR": [17.4500, 78.3800],
    "MIYAPUR ALLWYN COLONY 'X' ROAD": [17.4520, 78.3780],
    "MIYAPUR X ROAD": [17.4480, 78.3820],
    "SUNCITY": [17.4450, 78.3700],
    "ASHOK NAGAR": [17.3800, 78.4200],
    "BEERAMGUDA": [17.3700, 78.4100],
    "DMART": [17.4000, 78.4600],
    "MUTHANGI": [17.3600, 78.4000],
    "PATANCHERU": [17.3500, 78.3900],
    "SANGAREDDY X ROAD": [17.3200, 78.3600],
    "SANGAREDDY": [17.3100, 78.3500],
    "COCOCOLA": [17.3400, 78.3800],
    "AS RAO NAGAR": [17.4800, 78.5200],
    "BAHADOORPALLY": [17.4600, 78.5000],
    "BOWENPALLY": [17.4400, 78.4900],
    "BOWENPALLY MARKET": [17.4420, 78.4920],
    "DAMMAIGUDA": [17.4900, 78.5300],
    "JEEDIMETLA BUS DEPO": [17.4500, 78.4950],
    "KOMPALLY": [17.5000, 78.5100],
    "KUSHAY GUDA – CHARLLA PALLI 'X' ROAD": [17.5200, 78.5400],
    "NAGARAM": [17.5100, 78.5200],
    "NCL NORTH": [17.5050, 78.5150],
    "RADHIKA": [17.4300, 78.4800],
    "SUCHITHRA": [17.5000, 78.5000]
}

def load_solution_data():
    """Load the solution data."""
    solution_path = os.path.join(os.path.dirname(__file__), '..', 'output', 'optimal_routes.json')
    with open(solution_path, 'r') as f:
        return json.load(f)

def create_route_map(solution_data):
    """Create an interactive map with routes."""
    
    # Center map on College Campus
    center_lat, center_lon = STOP_COORDINATES["COLLEGE CAMPUS"]
    m = folium.Map(location=[center_lat, center_lon], zoom_start=11)
    
    # Colors for different routes
    colors = ['red', 'blue', 'green', 'purple', 'orange', 'darkred']
    
    # Add depot marker
    folium.Marker(
        STOP_COORDINATES["COLLEGE CAMPUS"],
        popup="COLLEGE CAMPUS (DEPOT)",
        icon=folium.Icon(color='red', icon='home')
    ).add_to(m)
    
    # Add route paths and stops
    for i, (bus_id, route_info) in enumerate(solution_data['routes'].items()):
        color = colors[i % len(colors)]
        route_stops = [stop['stop_name'] for stop in route_info['stops']]
        
        # Create route coordinates
        route_coords = []
        for stop_name in route_stops:
            if stop_name in STOP_COORDINATES:
                coord = STOP_COORDINATES[stop_name]
                route_coords.append(coord)
                
                # Add stop marker (skip depot as it's already added)
                if stop_name != "COLLEGE CAMPUS":
                    students = next(s['load_at_stop'] for s in route_info['stops'] if s['stop_name'] == stop_name)
                    folium.CircleMarker(
                        coord,
                        radius=8,
                        popup=f"{stop_name}<br>Load: {students} students",
                        color=color,
                        fillColor=color,
                        fillOpacity=0.7
                    ).add_to(m)
        
        # Add route line
        if len(route_coords) > 1:
            folium.PolyLine(
                route_coords,
                color=color,
                weight=4,
                opacity=0.8,
                popup=f"{bus_id}: {route_info['total_time_minutes']} min, {route_info['total_load']} students"
            ).add_to(m)
    
    return m

def main():
    st.set_page_config(page_title="Route Map Visualizer", layout="wide")
    st.title("🗺️ Bus Routes - Geographic Visualization")
    
    try:
        solution_data = load_solution_data()
        
        st.info("📍 This map shows approximate locations in Hyderabad area")
        
        # Create and display map
        route_map = create_route_map(solution_data)
        st_folium(route_map, width=1000, height=600)
        
        # Legend
        st.subheader("Route Legend")
        colors = ['🔴', '🔵', '🟢', '🟣', '🟠', '🔴']
        for i, (bus_id, route_info) in enumerate(solution_data['routes'].items()):
            color_emoji = colors[i % len(colors)]
            st.write(f"{color_emoji} **{bus_id.replace('_', ' ').title()}**: {route_info['total_time_minutes']} min, {route_info['total_load']} students")
            
    except Exception as e:
        st.error(f"Error: {e}")

if __name__ == '__main__':
    main()
