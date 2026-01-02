#!/usr/bin/env python3
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def load_data():
    with open('optimized_existing_routes.json', 'r') as f:
        optimized_data = json.load(f)
    with open('optimization_results.json.backup', 'r') as f:
        original_data = json.load(f)
    with open('travel_matrix.json', 'r') as f:
        matrix_data = json.load(f)
    return optimized_data, original_data, matrix_data

def calculate_route_time(stops, matrix_data):
    locations = matrix_data['locations']
    distance_matrix = matrix_data['distance_matrix']
    total_time = 0
    for i in range(len(stops) - 1):
        from_stop = stops[i]['stop']
        to_stop = stops[i + 1]['stop']
        try:
            from_idx = locations.index(from_stop)
            to_idx = locations.index(to_stop)
            total_time += distance_matrix[from_idx][to_idx]
        except ValueError:
            total_time += 600
    return total_time / 60

def create_corrected_tube_map(route_data, route_index, original_data, matrix_data):
    """Create tube map with proper spacing and correct student counts"""
    
    # Get stops with students > 0
    active_stops = [stop for stop in route_data['stops'] if stop['students'] > 0]
    
    # Add BVRITH at start
    bvrith_stop = {'stop': 'BVRITH', 'students': 0}
    active_stops.insert(0, bvrith_stop)
    
    print(f"🔍 Route {route_data['bus_id']} stops and student counts:")
    for stop in active_stops:
        print(f"   {stop['stop']}: {stop['students']} students")
    
    if len(active_stops) < 2:
        return None
    
    fig, ax = plt.subplots(figsize=(24, 14))  # Larger figure for better spacing
    
    route_color = '#E32017'  # Red color
    
    # Calculate positions with more spacing
    n_stops = len(active_stops)
    x_positions = np.linspace(2, 22, n_stops)  # More spread out
    y_positions = 7 + 2.5 * np.sin(np.linspace(0, np.pi, n_stops))
    
    # Draw route line
    ax.plot(x_positions, y_positions, color=route_color, linewidth=10, 
            solid_capstyle='round', alpha=0.8, zorder=2)
    
    # Draw stops
    for i, (stop, x, y) in enumerate(zip(active_stops, x_positions, y_positions)):
        if stop['stop'] == 'BVRITH':
            circle = plt.Circle((x, y), 0.4, color='white', ec='red', linewidth=4, zorder=4)
            ax.add_patch(circle)
            ax.text(x, y, 'START', ha='center', va='center', fontsize=9, fontweight='bold', zorder=5)
        else:
            circle = plt.Circle((x, y), 0.35, color='white', ec=route_color, linewidth=3, zorder=4)
            ax.add_patch(circle)
        
        # Stop name with better spacing - FIXED
        stop_name = stop['stop'].replace('_', ' ')
        
        # Better positioning to avoid overlap
        text_y = y - 2.0 if i % 2 == 0 else y + 2.0
        text_va = 'top' if i % 2 == 0 else 'bottom'
        
        # Adjust font size based on name length
        font_size = 8 if len(stop_name) > 20 else 9
        
        ax.text(x, text_y, stop_name, ha='center', va=text_va, 
               fontsize=font_size, fontweight='bold', rotation=0,
               bbox=dict(boxstyle="round,pad=0.4", facecolor='white', alpha=0.95, 
                        edgecolor=route_color, linewidth=1.5))
        
        # FIXED: Show actual student count, not "2"
        if stop['students'] > 0:
            badge_y = y + 0.8 if i % 2 == 0 else y - 0.8
            badge = plt.Circle((x, badge_y), 0.3, color='#FF4444', zorder=5)
            ax.add_patch(badge)
            ax.text(x, badge_y, str(stop['students']), ha='center', va='center', 
                   fontsize=10, fontweight='bold', color='white', zorder=6)
    
    # Time comparison
    optimized_time = calculate_route_time(route_data['stops'], matrix_data)
    original_time = 0
    if route_index < len(original_data['routes']):
        original_time = calculate_route_time(original_data['routes'][route_index]['stops'], matrix_data)
    
    time_saved = original_time - optimized_time
    
    # Route info
    info_text = f"🚌 {route_data['bus_id']}\n"
    info_text += f"👥 Total Students: {route_data['students_served']}\n"
    info_text += f"⏱️ Before: {original_time:.0f} min\n"
    info_text += f"⏱️ After: {optimized_time:.0f} min\n"
    info_text += f"💾 Saved: {time_saved:.0f} min\n"
    info_text += f"🛑 Active Stops: {len(active_stops)-1}"  # -1 for BVRITH
    
    ax.text(1, 11, info_text, ha='left', va='top', fontsize=12, fontweight='bold',
           bbox=dict(boxstyle="round,pad=0.6", facecolor='lightblue', alpha=0.9, 
                    edgecolor='blue', linewidth=2))
    
    # Title
    ax.set_title(f"CORRECTED ROUTE MAP - {route_data['bus_id']}", 
                fontsize=18, fontweight='bold', pad=30)
    
    # Legend
    ax.text(1, 2, "🔴 Student Count", fontsize=11, fontweight='bold', color='#FF4444')
    ax.text(6, 2, "⚪ Bus Stop", fontsize=11, fontweight='bold', color=route_color)
    ax.text(11, 2, "🔴 College Start", fontsize=11, fontweight='bold', color='red')
    
    ax.set_xlim(0, 24)
    ax.set_ylim(1, 13)
    ax.set_aspect('equal')
    ax.axis('off')
    
    plt.tight_layout()
    return fig

def main():
    print("🚌 CORRECTED TUBE MAP VISUALIZER")
    print("=" * 50)
    
    try:
        optimized_data, original_data, matrix_data = load_data()
        
        print("📋 Available Routes:")
        for i, route in enumerate(optimized_data['routes'], 1):
            print(f"   {i:2d}. {route['bus_id']} - {route['students_served']} students")
        
        choice = input(f"\nSelect route (1-{len(optimized_data['routes'])}): ")
        route_idx = int(choice) - 1
        
        if 0 <= route_idx < len(optimized_data['routes']):
            route = optimized_data['routes'][route_idx]
            
            fig = create_corrected_tube_map(route, route_idx, original_data, matrix_data)
            
            if fig:
                filename = f"corrected_tube_map_{route['bus_id']}.png"
                fig.savefig(filename, dpi=300, bbox_inches='tight')
                print(f"💾 Corrected tube map saved as: {filename}")
                plt.show()
                plt.close(fig)
        else:
            print("❌ Invalid route number")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
