import json
import matplotlib.pyplot as plt

def load_route_data():
    routes = {}
    files = ['route_data_1.json', 'route_data_2.json', 'route_data_11.json', 'route_data_12.json']
    route_names = ['Route 1', 'Route 2', 'Route 11', 'Route 12']
    
    for i, file in enumerate(files):
        with open(file, 'r') as f:
            data = json.load(f)
            route_key = list(data['routes'].keys())[0]
            routes[route_names[i]] = data['routes'][route_key]
    return routes

def create_tube_map():
    routes = load_route_data()
    
    fig, ax = plt.subplots(figsize=(32, 16))
    
    # Central hub - College Campus
    hub_x, hub_y = 0, 8
    ax.scatter(hub_x, hub_y, c='darkslategray', s=500, zorder=4, edgecolors='black', linewidth=3)
    ax.text(hub_x, hub_y+3, 'COLLEGE CAMPUS', ha='center', va='bottom', fontsize=14, 
            fontweight='bold', bbox=dict(boxstyle="round,pad=0.5", facecolor="yellow", alpha=0.9))
    
    colors = {'Route 1': 'red', 'Route 2': 'blue', 'Route 11': 'green', 'Route 12': 'purple'}
    y_positions = {'Route 1': hub_y + 4, 'Route 2': hub_y + 2, 'Route 11': hub_y - 2, 'Route 12': hub_y - 4}
    spacing = 7
    
    for route_name, route_data in routes.items():
        stops = route_data['stops'][1:]  # Skip College Campus
        y = y_positions[route_name]
        color = colors[route_name]
        
        for i, stop in enumerate(stops, 1):
            x = i * spacing
            ax.scatter(x, y, c=color, s=250, zorder=3, edgecolors='black', linewidth=2, alpha=0.7)
            
            # Connect with lines
            if i == 1:
                ax.plot([hub_x, x], [hub_y, y], color, linewidth=8, alpha=0.8)
            else:
                ax.plot([x-spacing, x], [y, y], color, linewidth=8, alpha=0.8)
            
            # Add stop names
            ax.text(x, y+3, stop, ha='center', va='bottom', fontsize=8, 
                    fontweight='bold', rotation=90, 
                    bbox=dict(boxstyle="round,pad=0.3", facecolor=color, alpha=0.7))
        
        # Route label
        max_x = len(stops) * spacing
        ax.text(max_x + 5, y, route_name, fontsize=18, fontweight='bold', color=color, va='center')
    
    ax.set_title('Bus Network Tube Map - Routes 1, 2, 11, 12\nStarting from College Campus Hub', 
                 fontsize=24, fontweight='bold', pad=60)
    
    max_route_length = max(len(route['stops']) for route in routes.values())
    ax.set_xlim(-5, max_route_length * spacing + 15)
    ax.set_ylim(-10, 20)
    ax.axis('off')
    
    plt.tight_layout()
    plt.savefig('tube_map.png', dpi=300, bbox_inches='tight')
    plt.show()

if __name__ == "__main__":
    create_tube_map()
