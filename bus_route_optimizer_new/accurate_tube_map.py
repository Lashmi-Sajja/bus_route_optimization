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

def create_accurate_tube_map(route_data, route_index, original_data, matrix_data):
    """Create tube map with ALL stops from the actual route"""
    
    # Get ALL stops with students (not just BVRITH)
    all_stops = route_data['stops']
    active_stops = [stop for stop in all_stops if stop['students'] > 0]
    
    # Add BVRITH at the beginning if not present
    if not any(stop['stop'] == 'BVRITH' for stop in active_stops):
        bvrith_stop = {'stop': 'BVRITH', 'students': 0}
        active_stops.insert(0, bvrith_stop)
    
    print(f"🔍 Route {route_data['bus_id']} stops: {[stop['stop'] for stop in active_stops]}")
    
    if len(active_stops) < 2:
        print(f"⚠️  Route {route_data['bus_id']} has insufficient stops")
        return None
    
    fig, ax = plt.subplots(figsize=(20, 12))
    
    # Colors
    colors = ['#E32017', '#0019A8', '#FFD320', '#00A166', '#F386A1', 
              '#9B0058', '#000000', '#8F9155', '#FF6600', '#84B817']
    route_color = colors[route_index % len(colors)]
    
    # Calculate positions - spread them out more for readability
    n_stops = len(active_stops)
    x_positions = np.linspace(1, 19, n_stops)
    
    # Create a more curved path for visual appeal
    if n_stops > 3:
        y_positions = 6 + 2 * np.sin(np.linspace(0, np.pi, n_stops))
    else:
        y_positions = [6] * n_stops
    
    # Draw route line
    ax.plot(x_positions, y_positions, color=route_color, linewidth=8, 
            solid_capstyle='round', alpha=0.8, zorder=2)
    
    # Draw stops
    for i, (stop, x, y) in enumerate(zip(active_stops, x_positions, y_positions)):
        if stop['stop'] == 'BVRITH':
            circle = plt.Circle((x, y), 0.4, color='white', ec='red', linewidth=4, zorder=4)
            ax.add_patch(circle)
            ax.text(x, y, 'START', ha='center', va='center', fontsize=8, fontweight='bold', zorder=5)
        else:
            circle = plt.Circle((x, y), 0.3, color='white', ec=route_color, linewidth=3, zorder=4)
            ax.add_patch(circle)
        
        # Stop name - show FULL name clearly
        stop_name = stop['stop'].replace('_', ' ')
        
        # Alternate text position for better readability
        text_y = y - 1.5 if i % 2 == 0 else y + 1.5
        text_va = 'top' if i % 2 == 0 else 'bottom'
        
        # Use smaller font for long names
        font_size = 8 if len(stop_name) > 15 else 9
        
        ax.text(x, text_y, stop_name, ha='center', va=text_va, 
               fontsize=font_size, fontweight='bold', rotation=0,
               bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.9, 
                        edgecolor=route_color, linewidth=1))
        
        # Student count
        if stop['students'] > 0:
            badge_y = y + 0.7 if i % 2 == 0 else y - 0.7
            badge = plt.Circle((x, badge_y), 0.25, color='#FF4444', zorder=5)
            ax.add_patch(badge)
            ax.text(x, badge_y, str(stop['students']), ha='center', va='center', 
                   fontsize=9, fontweight='bold', color='white', zorder=6)
    
    # Time comparison
    optimized_time = calculate_route_time(route_data['stops'], matrix_data)
    original_time = 0
    if route_index < len(original_data['routes']):
        original_time = calculate_route_time(original_data['routes'][route_index]['stops'], matrix_data)
    
    time_saved = original_time - optimized_time
    capacity = route_data.get('bus_capacity', 50)
    
    # Route info with time comparison
    info_text = f"🚌 {route_data['bus_id']}\n"
    info_text += f"👥 Students: {route_data['students_served']}/{capacity}\n"
    info_text += f"⏱️ Before: {original_time:.0f} min\n"
    info_text += f"⏱️ After: {optimized_time:.0f} min\n"
    info_text += f"💾 Saved: {time_saved:.0f} min ({(time_saved/original_time*100):.1f}%)" if original_time > 0 else f"💾 Time: {optimized_time:.0f} min"
    info_text += f"\n🛑 Stops: {len(active_stops)}"
    
    ax.text(0.5, 9.5, info_text, ha='left', va='top', fontsize=11, fontweight='bold',
           bbox=dict(boxstyle="round,pad=0.5", facecolor=route_color, alpha=0.15, 
                    edgecolor=route_color, linewidth=2))
    
    # Title
    ax.set_title(f"ACCURATE ROUTE MAP - {route_data['bus_id']}", 
                fontsize=16, fontweight='bold', pad=20)
    
    # Show route path at bottom
    route_path = " → ".join([stop['stop'] for stop in active_stops])
    ax.text(10, 1, f"Route Path: {route_path}", ha='center', va='center', 
           fontsize=8, style='italic', wrap=True,
           bbox=dict(boxstyle="round,pad=0.3", facecolor='lightyellow', alpha=0.8))
    
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 11)
    ax.set_aspect('equal')
    ax.axis('off')
    
    plt.tight_layout()
    return fig

def main():
    print("🚌 ACCURATE TUBE MAP VISUALIZER")
    print("=" * 50)
    print("Using the correct route data from optimized_existing_routes.json")
    print("=" * 50)
    
    try:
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
                    
                    # Create accurate tube map
                    fig = create_accurate_tube_map(route, route_idx, original_data, matrix_data)
                    
                    if fig:
                        filename = f"accurate_tube_map_{route['bus_id']}.png"
                        fig.savefig(filename, dpi=300, bbox_inches='tight')
                        print(f"💾 Accurate tube map saved as: {filename}")
                        plt.show()
                        plt.close(fig)
                else:
                    print("❌ Invalid route number")
                    
            except ValueError:
                print("❌ Please enter a valid number")
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
                
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        print("Make sure optimized_existing_routes.json exists")

if __name__ == "__main__":
    main()
