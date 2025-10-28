#!/usr/bin/env python3
import json
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

def create_single_route_tube_map(route_data, route_index, title_prefix=""):
    """Create a London Underground style tube map for a single route"""
    
    # Filter active stops (with students or BVRITH)
    active_stops = []
    for stop in route_data['stops']:
        if stop['students'] > 0 or stop['stop'] == 'BVRITH':
            active_stops.append(stop)
    
    if len(active_stops) < 2:
        print(f"⚠️  Route {route_data['bus_id']} has insufficient stops for visualization")
        return None
    
    # Create figure
    fig, ax = plt.subplots(figsize=(18, 8))
    
    # Route colors (London Underground inspired)
    colors = ['#E32017', '#0019A8', '#FFD320', '#00A166', '#F386A1', 
              '#9B0058', '#000000', '#8F9155', '#TTC633', '#84B817']
    route_color = colors[route_index % len(colors)]
    
    # Calculate positions for stops
    n_stops = len(active_stops)
    
    # Create a curved path like tube map
    x_positions = np.linspace(2, 16, n_stops)
    
    # Add some curve variation
    if n_stops > 3:
        curve_factor = 0.8
        y_base = 5
        y_positions = []
        for i in range(n_stops):
            if i < n_stops // 3:
                y_positions.append(y_base + curve_factor * np.sin(i * np.pi / (n_stops // 3)))
            elif i < 2 * n_stops // 3:
                y_positions.append(y_base + curve_factor)
            else:
                remaining = n_stops - i
                y_positions.append(y_base + curve_factor * np.sin(remaining * np.pi / (n_stops // 3)))
    else:
        y_positions = [5] * n_stops
    
    # Draw the main route line
    ax.plot(x_positions, y_positions, color=route_color, linewidth=12, 
            solid_capstyle='round', alpha=0.9, zorder=2)
    
    # Draw stops
    for i, (stop, x, y) in enumerate(zip(active_stops, x_positions, y_positions)):
        
        # Stop circle (larger for BVRITH)
        if stop['stop'] == 'BVRITH':
            circle = plt.Circle((x, y), 0.4, color='white', ec='black', linewidth=3, zorder=4)
            ax.add_patch(circle)
            # Add college icon
            ax.text(x, y, '🏫', ha='center', va='center', fontsize=16, zorder=5)
        else:
            circle = plt.Circle((x, y), 0.25, color='white', ec=route_color, linewidth=3, zorder=4)
            ax.add_patch(circle)
        
        # Stop name with better positioning
        stop_name = stop['stop'].replace('_', ' ').replace('X ROAD', 'X-ROAD')
        
        # Alternate text position (above/below) for better readability
        text_y = y - 1.2 if i % 2 == 0 else y + 1.2
        text_va = 'top' if i % 2 == 0 else 'bottom'
        
        # Stop name
        ax.text(x, text_y, stop_name, ha='center', va=text_va, 
               fontsize=11, fontweight='bold', 
               bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8))
        
        # Student count badge
        if stop['students'] > 0:
            badge_y = y + 0.8 if i % 2 == 0 else y - 0.8
            
            # Student count circle
            badge = plt.Circle((x, badge_y), 0.3, color='#FF6B35', zorder=5)
            ax.add_patch(badge)
            ax.text(x, badge_y, str(stop['students']), ha='center', va='center', 
                   fontsize=10, fontweight='bold', color='white', zorder=6)
    
    # Route information panel
    info_x, info_y = 1, 7.5
    info_width, info_height = 6, 2
    
    # Info box background
    info_box = patches.FancyBboxPatch(
        (info_x, info_y), info_width, info_height,
        boxstyle="round,pad=0.2", 
        facecolor=route_color, alpha=0.1,
        edgecolor=route_color, linewidth=2
    )
    ax.add_patch(info_box)
    
    # Route info text
    total_students = route_data['students_served']
    capacity = route_data.get('bus_capacity', 50)
    utilization = (total_students / capacity) * 100
    
    info_text = f"🚌 {route_data['bus_id']}\n"
    info_text += f"👥 Students: {total_students}/{capacity} ({utilization:.0f}%)\n"
    info_text += f"🛑 Active Stops: {len([s for s in active_stops if s['students'] > 0])}"
    
    ax.text(info_x + info_width/2, info_y + info_height/2, info_text, 
           ha='center', va='center', fontsize=12, fontweight='bold')
    
    # Legend
    legend_y = 2
    ax.text(2, legend_y, "🏫 College Campus", fontsize=10, va='center')
    ax.text(6, legend_y, "⭕ Bus Stop", fontsize=10, va='center')
    ax.text(10, legend_y, "🔴 Student Count", fontsize=10, va='center')
    
    # Title
    ax.set_title(f"{title_prefix}ROUTE MAP: {route_data['bus_id']}", 
                fontsize=18, fontweight='bold', pad=20)
    
    # Set limits and styling
    ax.set_xlim(0, 18)
    ax.set_ylim(0, 10)
    ax.set_aspect('equal')
    ax.axis('off')
    
    # Add grid background (subtle)
    ax.grid(True, alpha=0.1, linestyle='-', linewidth=0.5)
    
    plt.tight_layout()
    return fig

def load_and_display_route(route_number):
    """Load data and display specific route"""
    try:
        # Load optimization results
        with open('optimization_results.json', 'r') as f:
            data = json.load(f)
        
        if route_number < 1 or route_number > len(data['routes']):
            print(f"❌ Invalid route number. Available routes: 1-{len(data['routes'])}")
            return
        
        route = data['routes'][route_number - 1]
        fig = create_single_route_tube_map(route, route_number - 1, "OPTIMIZED ")
        
        if fig:
            plt.show()
            
            # Save the figure
            filename = f"tube_map_route_{route_number}.png"
            fig.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"💾 Tube map saved as: {filename}")
        
    except FileNotFoundError as e:
        print(f"❌ Error: Could not find required file - {e}")
    except Exception as e:
        print(f"❌ Error creating tube map: {e}")

if __name__ == "__main__":
    # Interactive mode
    try:
        with open('optimization_results.json', 'r') as f:
            data = json.load(f)
        
        print("🚌 TUBE MAP GENERATOR")
        print("=" * 40)
        print("Available routes:")
        
        for i, route in enumerate(data['routes'], 1):
            print(f"  {i:2d}. {route['bus_id']} ({route['students_served']} students)")
        
        while True:
            try:
                choice = input(f"\nEnter route number (1-{len(data['routes'])}) or 'q' to quit: ")
                if choice.lower() == 'q':
                    break
                
                route_num = int(choice)
                load_and_display_route(route_num)
                
            except ValueError:
                print("❌ Please enter a valid number or 'q' to quit")
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
                
    except FileNotFoundError:
        print("❌ optimization_results.json not found. Please run the optimization first.")
