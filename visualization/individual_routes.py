import json
import re
import matplotlib.pyplot as plt
import numpy as np
import os
from matplotlib.patches import FancyBboxPatch
import matplotlib.patches as mpatches

# Set style
plt.style.use('seaborn-v0_8-whitegrid')

def load_before_routes(file_path):
    """Load before routes from JSON"""
    with open(file_path, 'r') as f:
        data = json.load(f)
    
    routes = {}
    for route in data['routes']:
        stops = []
        student_counts = {}
        
        for stop_data in route['stops']:
            stop_name = stop_data['stop_name']
            students = stop_data['student_count']
            stops.append(stop_name)
            if students > 0:
                student_counts[stop_name] = students
        
        routes[route['bus_id']] = {
            'stops': stops,
            'student_counts': student_counts
        }
    
    return routes

def load_optimized_routes(file_path):
    """Load optimized routes from JSON"""
    with open(file_path, 'r') as f:
        data = json.load(f)
    
    routes = {}
    for route in data['routes']:
        stops = ['BVRITH']  # Always start with BVRITH
        student_counts = {'BVRITH': 0}  # No students board at BVRITH
        
        for stop_data in route['stops']:
            stop_name = stop_data['stop_name']
            students = stop_data['student_count']
            stops.append(stop_name)
            if students > 0:
                student_counts[stop_name] = students
        
        routes[route['bus_id']] = {
            'stops': stops,
            'student_counts': student_counts
        }
    
    return routes

def create_single_route_comparison(route_id, before_data, after_data):
    """Create metro style comparison for a single route"""
    fig = plt.figure(figsize=(22, 14))  # Increased size
    fig.patch.set_facecolor('#f0f0f0')
    
    # Metro style title
    fig.suptitle(f'{route_id}', 
                fontsize=22, fontweight='bold', y=0.88, color='#2c3e50')  # Moved even closer
    
    # Create subplots
    ax1 = plt.subplot(2, 1, 1)
    ax2 = plt.subplot(2, 1, 2)
    
    # Metro line colors
    before_color = '#e74c3c'  # Red line
    after_color = '#27ae60'   # Green line
    
    # Before
    if before_data:
        draw_pretty_route(before_data, "BEFORE Optimization", ax1, before_color, '')
    else:
        ax1.text(0.5, 0.5, 'Route not found in original network', 
                ha='center', va='center', transform=ax1.transAxes, 
                fontsize=16, color='#7f8c8d')
        ax1.set_title("BEFORE Optimization", fontsize=16, fontweight='bold', color=before_color)
    
    # After
    if after_data:
        draw_pretty_route(after_data, "AFTER Optimization", ax2, after_color, '')
    else:
        ax2.text(0.5, 0.5, 'Route not found in optimized network', 
                ha='center', va='center', transform=ax2.transAxes,
                fontsize=16, color='#7f8c8d')
        ax2.set_title("AFTER Optimization", fontsize=16, fontweight='bold', color=after_color)
    
    plt.tight_layout()
    plt.subplots_adjust(top=0.85, bottom=0.1, hspace=0.05)  # Minimal space between subplots
    return fig

def draw_pretty_route(route_data, title, ax, color, icon):
    """Draw a linear metro map style route"""
    stops = route_data.get('stops', [])
    student_counts = route_data.get('student_counts', {})
    
    if not stops:
        ax.text(0.5, 0.5, 'No stops found', ha='center', va='center', 
               transform=ax.transAxes, fontsize=14, color='#7f8c8d')
        ax.set_title(title, fontsize=16, fontweight='bold', color=color)
        return
    
    # Linear metro positioning with maximum spacing for no overlap
    num_stops = len(stops)
    x_positions = [i * 50 for i in range(num_stops)]  # Much larger spacing for long routes
    y_positions = [1] * num_stops
    
    # Draw metro line
    if num_stops > 1:
        ax.plot(x_positions, y_positions, color=color, linewidth=8, 
               alpha=0.9, solid_capstyle='round', zorder=1)
        ax.plot(x_positions, y_positions, color='white', linewidth=3, 
               alpha=0.9, solid_capstyle='round', zorder=2)
    
    # Draw metro stations
    for i, stop in enumerate(stops):
        x, y = x_positions[i], y_positions[i]
        
        # Station circle
        station_circle = plt.Circle((x, y), 0.5, color='white', zorder=3)
        ax.add_patch(station_circle)
        
        station_border = plt.Circle((x, y), 0.5, fill=False, edgecolor=color, 
                                   linewidth=4, zorder=4)
        ax.add_patch(station_border)
        
        inner_dot = plt.Circle((x, y), 0.2, color=color, zorder=5)
        ax.add_patch(inner_dot)
        
        # Station name - smart wrapping for long names with punctuation
        # Handle parentheses first
        if '(' in stop and ')' in stop:
            # Split at opening parenthesis
            main_part = stop.split('(')[0].strip()
            paren_part = '(' + stop.split('(')[1]
            stop_text = f"{main_part}\n{paren_part}"
        # Then handle commas
        elif ',' in stop:
            parts = [part.strip() for part in stop.split(',')]
            if len(parts) == 2:
                stop_text = f"{parts[0]}\n{parts[1]}"
            else:
                stop_text = '\n'.join(parts[:3])  # Max 3 lines
        else:
            # Split by words
            words = stop.split()
            if len(words) > 4:  # Very long names get 3 lines
                third = len(words) // 3
                line1 = ' '.join(words[:third])
                line2 = ' '.join(words[third:2*third])
                line3 = ' '.join(words[2*third:])
                stop_text = f"{line1}\n{line2}\n{line3}"
            elif len(words) > 2:  # Medium names get 2 lines
                mid = len(words) // 2
                line1 = ' '.join(words[:mid])
                line2 = ' '.join(words[mid:])
                stop_text = f"{line1}\n{line2}"
            else:  # Short names stay single line
                stop_text = stop
            
        # Alternating above/below with much more space from line
        text_y = y + (15.0 if i % 2 == 0 else -15.0)  # Much farther from line
        
        # Draw connecting line from stop node to text box
        ax.plot([x, x], [y, text_y], color=color, linewidth=3, alpha=0.8, linestyle='-')
        
        ax.text(x, text_y, stop_text, ha='center', 
               va='bottom' if text_y > y else 'top',
               fontsize=12, fontweight='bold', color='#2c3e50',  # Smaller font for long routes
               bbox=dict(boxstyle="round,pad=0.3", facecolor='white', 
                        edgecolor=color, alpha=0.95, linewidth=2))
        
        # Student count badge - positioned opposite to text
        if stop in student_counts and student_counts[stop] > 0:
            count = student_counts[stop]
            badge_color = '#e74c3c' if count > 15 else '#f39c12' if count > 8 else '#3498db'
            badge_y = y - (3.0 if text_y > y else -3.0)  # Opposite side from text
            
            ax.text(x, badge_y, str(count), ha='center', va='center', 
                   fontsize=12, fontweight='bold', color='white',
                   bbox=dict(boxstyle="circle,pad=0.5", facecolor=badge_color, 
                            edgecolor='white', linewidth=2, alpha=0.95))
    
    # Metro style title - closer to content
    line_name = title.replace('Route_', 'Line ').replace(' Optimization', '')
    
    # Add info card next to the title
    total_students = sum(student_counts.values())
    info_text = f'Passengers: {total_students} | Stops: {len(stops)}'
    
    ax.set_title(f"{line_name}     {info_text}", fontsize=18, fontweight='bold', color=color, pad=15)
    
    # Set limits with maximum space to avoid any overlap
    if num_stops > 0:
        ax.set_xlim(-10, max(x_positions) + 10)
        ax.set_ylim(-20, 20)  # Expanded for farther text boxes
    
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_facecolor('#f8f9fa')

def main():
    # File paths
    before_file = '../bus_route_optimizer/before_routes.json'
    after_file = '../bus_route_optimizer/optimized_results.json'
    
    try:
        print("Creating enhanced route visualizations...")
        original_routes = load_before_routes(before_file)
        optimized_routes = load_optimized_routes(after_file)
        
        # Get all unique route IDs
        all_routes = set(original_routes.keys()) | set(optimized_routes.keys())
        
        print(f"Generating {len(all_routes)} route comparisons...")
        
        for route_id in sorted(all_routes):
            before_data = original_routes.get(route_id)
            after_data = optimized_routes.get(route_id)
            
            fig = create_single_route_comparison(route_id, before_data, after_data)
            
            filename = f'{route_id}_comparison.png'
            fig.savefig(filename, dpi=300, bbox_inches='tight', 
                       facecolor='#f8f9fa', edgecolor='none')
            plt.close(fig)
            
            print(f"Saved: {filename}")
        
        print(f"\nAll route visualizations saved!")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
