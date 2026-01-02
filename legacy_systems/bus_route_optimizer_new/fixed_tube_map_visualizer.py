#!/usr/bin/env python3
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def load_data():
    with open('optimization_results.json', 'r') as f:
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

def create_tube_map_with_comparison(route_data, route_index, original_data, matrix_data):
    """Create tube map with time comparison and proper stop names"""
    
    active_stops = [stop for stop in route_data['stops'] if stop['students'] > 0 or stop['stop'] == 'BVRITH']
    
    if len(active_stops) < 2:
        print(f"⚠️  Route {route_data['bus_id']} has insufficient stops")
        return None
    
    fig, ax = plt.subplots(figsize=(18, 12))
    
    # Colors
    colors = ['#E32017', '#0019A8', '#FFD320', '#00A166', '#F386A1', 
              '#9B0058', '#000000', '#8F9155', '#FF6600', '#84B817']
    route_color = colors[route_index % len(colors)]
    
    # Calculate positions
    n_stops = len(active_stops)
    x_positions = np.linspace(2, 16, n_stops)
    y_positions = 6 + 1.5 * np.sin(np.linspace(0, np.pi, n_stops))
    
    # Draw route line
    ax.plot(x_positions, y_positions, color=route_color, linewidth=10, 
            solid_capstyle='round', alpha=0.8, zorder=2)
    
    # Draw stops
    for i, (stop, x, y) in enumerate(zip(active_stops, x_positions, y_positions)):
        if stop['stop'] == 'BVRITH':
            circle = plt.Circle((x, y), 0.4, color='white', ec='red', linewidth=4, zorder=4)
            ax.add_patch(circle)
            ax.text(x, y, 'COLLEGE', ha='center', va='center', fontsize=9, fontweight='bold', zorder=5)
        else:
            circle = plt.Circle((x, y), 0.3, color='white', ec=route_color, linewidth=3, zorder=4)
            ax.add_patch(circle)
        
        # Stop name - FIXED: Show full stop name clearly
        stop_name = stop['stop'].replace('_', ' ')
        text_y = y - 1.2 if i % 2 == 0 else y + 1.2
        text_va = 'top' if i % 2 == 0 else 'bottom'
        
        ax.text(x, text_y, stop_name, ha='center', va=text_va, 
               fontsize=10, fontweight='bold', rotation=0,
               bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.9, edgecolor=route_color))
        
        # Student count
        if stop['students'] > 0:
            badge_y = y + 0.6 if i % 2 == 0 else y - 0.6
            badge = plt.Circle((x, badge_y), 0.25, color='#FF4444', zorder=5)
            ax.add_patch(badge)
            ax.text(x, badge_y, str(stop['students']), ha='center', va='center', 
                   fontsize=9, fontweight='bold', color='white', zorder=6)
    
    # FIXED: Add time comparison
    optimized_time = calculate_route_time(route_data['stops'], matrix_data)
    original_time = 0
    if route_index < len(original_data['routes']):
        original_time = calculate_route_time(original_data['routes'][route_index]['stops'], matrix_data)
    
    time_saved = original_time - optimized_time
    capacity = route_data.get('bus_capacity', 50)
    utilization = (route_data['students_served'] / capacity) * 100
    
    # Route info with time comparison
    info_text = f"🚌 {route_data['bus_id']}\n"
    info_text += f"👥 Students: {route_data['students_served']}/{capacity} ({utilization:.0f}%)\n"
    info_text += f"⏱️ Before: {original_time:.0f} min\n"
    info_text += f"⏱️ After: {optimized_time:.0f} min\n"
    info_text += f"💾 Saved: {time_saved:.0f} min ({(time_saved/original_time*100):.1f}%)" if original_time > 0 else f"💾 Time: {optimized_time:.0f} min"
    
    ax.text(1, 9, info_text, ha='left', va='top', fontsize=12, fontweight='bold',
           bbox=dict(boxstyle="round,pad=0.5", facecolor=route_color, alpha=0.15, edgecolor=route_color, linewidth=2))
    
    # Title
    ax.set_title(f"OPTIMIZED ROUTE MAP - {route_data['bus_id']}", 
                fontsize=16, fontweight='bold', pad=20)
    
    ax.set_xlim(0, 18)
    ax.set_ylim(2, 11)
    ax.set_aspect('equal')
    ax.axis('off')
    
    plt.tight_layout()
    return fig

def main():
    print("🚌 FIXED TUBE MAP VISUALIZER")
    print("=" * 50)
    
    optimized_data, original_data, matrix_data = load_data()
    
    print("📋 Available Routes:")
    for i, route in enumerate(optimized_data['routes'], 1):
        print(f"   {i:2d}. {route['bus_id']} - {route['students_served']} students")
    
    while True:
        try:
            choice = input(f"\nSelect route (1-{len(optimized_data['routes'])}) or 'q' to quit: ")
            if choice.lower() == 'q':
                break
            
            route_idx = int(choice) - 1
            if 0 <= route_idx < len(optimized_data['routes']):
                route = optimized_data['routes'][route_idx]
                
                # Create tube map with comparison
                fig = create_tube_map_with_comparison(route, route_idx, original_data, matrix_data)
                
                if fig:
                    filename = f"fixed_tube_map_{route['bus_id']}.png"
                    fig.savefig(filename, dpi=300, bbox_inches='tight')
                    print(f"💾 Fixed tube map saved as: {filename}")
                    plt.show()
                    plt.close(fig)
            else:
                print("❌ Invalid route number")
                
        except ValueError:
            print("❌ Please enter a valid number")
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break

if __name__ == "__main__":
    main()
