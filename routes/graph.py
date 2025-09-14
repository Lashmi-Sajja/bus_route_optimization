import json
import matplotlib.pyplot as plt
import glob

def load_route_data():
    routes = {}
    json_files = glob.glob('route_data_*.json')
    for file in json_files:
        with open(file, 'r') as f:
            data = json.load(f)
            routes.update(data['routes'])
    return routes

def create_tube_map():
    routes = load_route_data()
    
    fig, ax = plt.subplots(figsize=(20, 14))
    ax.set_facecolor('white')
    
    # Route colors
    colors = {'route_3': '#E32017', 'route_4': '#0019A8', 'route_5': '#00782A', 
              'route_6': '#F3A9BB', 'route_7': '#9B0056', 'route_8': '#95CDBA'}
    
    # Simple grid positions - each route gets its own horizontal line
    route_y = {'route_3': 6, 'route_4': 5, 'route_5': 4, 'route_6': 3, 'route_7': 2, 'route_8': 1}
    
    # Draw each route as a horizontal line with stations
    for route_name, route_data in routes.items():
        stops = route_data['stops']
        y = route_y[route_name]
        color = colors[route_name]
        
        # Draw route line
        ax.plot([0, len(stops)-1], [y, y], color=color, linewidth=8, solid_capstyle='round')
        
        # Draw stations
        for i, stop in enumerate(stops):
            # Station circle
            ax.plot(i, y, 'o', color='white', markersize=12, markeredgecolor='black', markeredgewidth=2)
            
            # Station name
            short_name = stop.replace('X ROAD', '').replace('COLLEGE CAMPUS', 'COLLEGE')[:12]
            ax.text(i, y-0.3, short_name, rotation=45, fontsize=8, ha='right', va='top')
        
        # Route label
        ax.text(-0.5, y, route_name.replace('_', ' ').upper(), fontsize=12, fontweight='bold', 
               color=color, ha='right', va='center')
    
    ax.set_xlim(-2, 25)
    ax.set_ylim(0, 7)
    ax.axis('off')
    ax.set_title('Bus Route Map', fontsize=18, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig('simple_tube_map.png', dpi=300, bbox_inches='tight')
    plt.show()

if __name__ == "__main__":
    create_tube_map()
