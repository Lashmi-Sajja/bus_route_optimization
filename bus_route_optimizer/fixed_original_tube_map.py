#!/usr/bin/env python3
import json
import matplotlib.pyplot as plt
import numpy as np

def create_fixed_tube_map(route_data, route_index, original_data, matrix_data):
    active_stops = [stop for stop in route_data['stops'] if stop['students'] > 0 or stop['stop'] == 'BVRITH']
    
    if len(active_stops) < 2:
        return None
    
    fig, ax = plt.subplots(figsize=(18, 12))
    
    colors = ['#E32017', '#0019A8', '#FFD320', '#00A166', '#F386A1']
    route_color = colors[route_index % len(colors)]
    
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
            ax.text(x, y, 'START', ha='center', va='center', fontsize=8, fontweight='bold', zorder=5)
        else:
            circle = plt.Circle((x, y), 0.3, color='white', ec=route_color, linewidth=3, zorder=4)
            ax.add_patch(circle)
        
        # FIXED: Smaller font size for stop names
        stop_name = stop['stop'].replace('_', ' ')
        text_y = y - 1.2 if i % 2 == 0 else y + 1.2
        text_va = 'top' if i % 2 == 0 else 'bottom'
        
        ax.text(x, text_y, stop_name, ha='center', va=text_va, 
               fontsize=7, fontweight='bold', rotation=0,  # Reduced from 10 to 7
               bbox=dict(boxstyle="round,pad=0.2", facecolor='white', alpha=0.9, edgecolor=route_color))
        
        # Student count
        if stop['students'] > 0:
            badge_y = y + 0.6 if i % 2 == 0 else y - 0.6
            badge = plt.Circle((x, badge_y), 0.25, color='#FF4444', zorder=5)
            ax.add_patch(badge)
            ax.text(x, badge_y, str(stop['students']), ha='center', va='center', 
                   fontsize=9, fontweight='bold', color='white', zorder=6)
    
    # Calculate times
    def calc_time(stops, matrix):
        total = 0
        for i in range(len(stops) - 1):
            try:
                from_idx = matrix['locations'].index(stops[i]['stop'])
                to_idx = matrix['locations'].index(stops[i + 1]['stop'])
                total += matrix['distance_matrix'][from_idx][to_idx]
            except:
                total += 600
        return total / 60
    
    optimized_time = calc_time(route_data['stops'], matrix_data)
    original_time = calc_time(original_data['routes'][route_index]['stops'], matrix_data) if route_index < len(original_data['routes']) else 0
    time_saved = original_time - optimized_time
    
    # FIXED: Move comparison box higher up
    info_text = f"🚌 {route_data['bus_id']}\n"
    info_text += f"👥 Students: {route_data['students_served']}\n"
    info_text += f"⏱️ Before: {original_time:.0f} min\n"
    info_text += f"⏱️ After: {optimized_time:.0f} min\n"
    info_text += f"💾 Saved: {time_saved:.0f} min"
    
    ax.text(1, 10, info_text, ha='left', va='top', fontsize=11, fontweight='bold',  # Moved from 9 to 10
           bbox=dict(boxstyle="round,pad=0.5", facecolor=route_color, alpha=0.15, edgecolor=route_color))
    
    ax.set_title(f"ROUTE MAP - {route_data['bus_id']}", fontsize=16, fontweight='bold', pad=20)
    
    ax.set_xlim(0, 18)
    ax.set_ylim(2, 11)
    ax.set_aspect('equal')
    ax.axis('off')
    
    plt.tight_layout()
    return fig

# Load and run
with open('optimized_existing_routes.json', 'r') as f:
    opt = json.load(f)
with open('optimization_results.json.backup', 'r') as f:
    orig = json.load(f)
with open('travel_matrix.json', 'r') as f:
    matrix = json.load(f)

route_idx = 0  # Route 1
fig = create_fixed_tube_map(opt['routes'][route_idx], route_idx, orig, matrix)
if fig:
    plt.savefig('fixed_route_1.png', dpi=300, bbox_inches='tight')
    plt.show()
