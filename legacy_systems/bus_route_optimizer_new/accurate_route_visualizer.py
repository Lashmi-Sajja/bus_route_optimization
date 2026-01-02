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

def create_comparison_tube_map(route_index, optimized_data, original_data, matrix_data):
    """Create side-by-side before/after tube map comparison"""
    
    optimized_route = optimized_data['routes'][route_index]
    original_route = original_data['routes'][route_index] if route_index < len(original_data['routes']) else None
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(24, 12))
    
    # Colors
    route_color = ['#E32017', '#0019A8', '#FFD320', '#00A166', '#F386A1'][route_index % 5]
    
    # ORIGINAL ROUTE (LEFT SIDE)
    if original_route:
        original_stops = [stop for stop in original_route['stops'] if stop['students'] > 0 or stop['stop'] == 'BVRITH']
        if len(original_stops) > 1:
            n_stops = len(original_stops)
            x_pos = np.linspace(1, 9, n_stops)
            y_pos = 6 + 2 * np.sin(np.linspace(0, np.pi, n_stops))
            
            # Draw route line
            ax1.plot(x_pos, y_pos, color=route_color, linewidth=8, alpha=0.7)
            
            # Draw stops
            for i, (stop, x, y) in enumerate(zip(original_stops, x_pos, y_pos)):
                if stop['stop'] == 'BVRITH':
                    circle = plt.Circle((x, y), 0.3, color='red', zorder=3)
                    ax1.text(x, y, 'START', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
                else:
                    circle = plt.Circle((x, y), 0.25, color=route_color, zorder=3)
                ax1.add_patch(circle)
                
                # Stop name
                stop_name = stop['stop'].replace('_', ' ')[:15]
                ax1.text(x, y-0.8, stop_name, ha='center', va='top', fontsize=9, 
                        rotation=45, fontweight='bold')
                
                # Student count
                if stop['students'] > 0:
                    ax1.text(x, y+0.4, str(stop['students']), ha='center', va='bottom', 
                            fontsize=10, fontweight='bold', color='darkblue')
        
        original_time = calculate_route_time(original_route['stops'], matrix_data)
        ax1.text(5, 9, f"BEFORE OPTIMIZATION\nTime: {original_time:.0f} min\nStudents: {original_route['students_served']}", 
                ha='center', va='center', fontsize=12, fontweight='bold',
                bbox=dict(boxstyle="round,pad=0.5", facecolor='lightcoral', alpha=0.8))
    
    ax1.set_title(f"ORIGINAL ROUTE - {optimized_route['bus_id']}", fontsize=14, fontweight='bold')
    ax1.set_xlim(0, 10)
    ax1.set_ylim(2, 10)
    ax1.axis('off')
    
    # OPTIMIZED ROUTE (RIGHT SIDE)
    optimized_stops = [stop for stop in optimized_route['stops'] if stop['students'] > 0 or stop['stop'] == 'BVRITH']
    if len(optimized_stops) > 1:
        n_stops = len(optimized_stops)
        x_pos = np.linspace(1, 9, n_stops)
        y_pos = 6 + 2 * np.sin(np.linspace(0, np.pi, n_stops))
        
        # Draw route line
        ax2.plot(x_pos, y_pos, color=route_color, linewidth=8, alpha=0.7)
        
        # Draw stops
        for i, (stop, x, y) in enumerate(zip(optimized_stops, x_pos, y_pos)):
            if stop['stop'] == 'BVRITH':
                circle = plt.Circle((x, y), 0.3, color='red', zorder=3)
                ax2.text(x, y, 'START', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
            else:
                circle = plt.Circle((x, y), 0.25, color=route_color, zorder=3)
            ax2.add_patch(circle)
            
            # Stop name
            stop_name = stop['stop'].replace('_', ' ')[:15]
            ax2.text(x, y-0.8, stop_name, ha='center', va='top', fontsize=9, 
                    rotation=45, fontweight='bold')
            
            # Student count
            if stop['students'] > 0:
                ax2.text(x, y+0.4, str(stop['students']), ha='center', va='bottom', 
                        fontsize=10, fontweight='bold', color='darkblue')
    
    optimized_time = calculate_route_time(optimized_route['stops'], matrix_data)
    original_time = calculate_route_time(original_route['stops'], matrix_data) if original_route else 0
    time_saved = original_time - optimized_time
    
    ax2.text(5, 9, f"AFTER OPTIMIZATION\nTime: {optimized_time:.0f} min\nStudents: {optimized_route['students_served']}\nSaved: {time_saved:.0f} min", 
            ha='center', va='center', fontsize=12, fontweight='bold',
            bbox=dict(boxstyle="round,pad=0.5", facecolor='lightgreen', alpha=0.8))
    
    ax2.set_title(f"OPTIMIZED ROUTE - {optimized_route['bus_id']}", fontsize=14, fontweight='bold')
    ax2.set_xlim(0, 10)
    ax2.set_ylim(2, 10)
    ax2.axis('off')
    
    # Overall comparison
    fig.suptitle(f"ROUTE COMPARISON: {optimized_route['bus_id']} | Time Saved: {time_saved:.0f} minutes ({(time_saved/original_time*100):.1f}% improvement)" if original_time > 0 else f"ROUTE: {optimized_route['bus_id']}", 
                fontsize=16, fontweight='bold')
    
    plt.tight_layout()
    return fig

def show_accurate_route_paths(route_index, optimized_data, original_data):
    """Show accurate route paths as text"""
    optimized_route = optimized_data['routes'][route_index]
    original_route = original_data['routes'][route_index] if route_index < len(original_data['routes']) else None
    
    print(f"\n📍 ACCURATE ROUTE PATHS - {optimized_route['bus_id']}")
    print("=" * 80)
    
    if original_route:
        print("🔴 ORIGINAL ROUTE:")
        original_path = " → ".join([stop['stop'] for stop in original_route['stops']])
        print(f"   {original_path}")
        
        print(f"\n🟢 OPTIMIZED ROUTE:")
        optimized_path = " → ".join([stop['stop'] for stop in optimized_route['stops']])
        print(f"   {optimized_path}")
        
        print(f"\n📊 CHANGES:")
        original_stops = set(stop['stop'] for stop in original_route['stops'])
        optimized_stops = set(stop['stop'] for stop in optimized_route['stops'])
        
        removed_stops = original_stops - optimized_stops
        added_stops = optimized_stops - original_stops
        
        if removed_stops:
            print(f"   ❌ Removed stops: {', '.join(removed_stops)}")
        if added_stops:
            print(f"   ✅ Added stops: {', '.join(added_stops)}")
        if not removed_stops and not added_stops:
            print(f"   🔄 Same stops, different order")

def main():
    print("🚌 ACCURATE ROUTE COMPARISON VISUALIZER")
    print("=" * 60)
    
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
                # Show accurate paths
                show_accurate_route_paths(route_idx, optimized_data, original_data)
                
                # Create comparison visualization
                fig = create_comparison_tube_map(route_idx, optimized_data, original_data, matrix_data)
                
                # Save and show
                filename = f"comparison_route_{route_idx+1}.png"
                fig.savefig(filename, dpi=300, bbox_inches='tight')
                print(f"\n💾 Comparison saved as: {filename}")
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
