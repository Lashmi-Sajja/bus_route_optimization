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
            stops = data['routes'][route_key]['stops']
            stops[0] = 'BVRITH'
            routes[route_names[i]] = {'stops': stops}
    return routes

def create_transit_map():
    routes = load_route_data()
    
    fig, ax = plt.subplots(figsize=(20, 14))
    ax.set_facecolor('white')
    
    colors = {'Route 1': '#E31E24', 'Route 2': '#0039A6', 'Route 11': '#00933C', 'Route 12': '#B933AD'}
    
    pos = {'BVRITH': (-15, 10)}
    
    # Route 1 (Red) - Going down from hub
    stops = routes['Route 1']['stops']
    for i, stop in enumerate(stops[1:], 1):
        pos[stop] = (-15, 10 - i * 3)
    
    # Route 2 (Blue) - Going right from hub
    stops = routes['Route 2']['stops']
    for i, stop in enumerate(stops[1:], 1):
        pos[stop] = (-15 + i * 3, 10)
    
    # Route 11 (Green) - Diagonal down-right from hub
    stops = routes['Route 11']['stops']
    for i, stop in enumerate(stops[1:], 1):
        pos[stop] = (-15 + i * 2, 10 - i * 2)
    
    # Route 12 (Purple) - Diagonal right-down from hub
    stops = routes['Route 12']['stops']
    for i, stop in enumerate(stops[1:], 1):
        pos[stop] = (-15 + i * 2.5, 10 - i * 1.5)
    
    # Draw clean geometric route lines
    for route_name, route_data in routes.items():
        stops = route_data['stops']
        color = colors[route_name]
        
        for i in range(len(stops)-1):
            x1, y1 = pos[stops[i]]
            x2, y2 = pos[stops[i+1]]
            ax.plot([x1, x2], [y1, y2], color=color, linewidth=4, 
                   solid_capstyle='round', zorder=1)
    
    # Draw stations
    for stop, (x, y) in pos.items():
        if stop == 'BVRITH':
            # Central interchange - larger distinctive marker
            ax.scatter(x, y, s=400, c='white', edgecolors='black', linewidth=4, zorder=3)
            ax.text(x, y-1.2, 'BVRITH', ha='center', va='top', fontsize=12, 
                   fontweight='bold', family='Arial')
        else:
            # Uniform white circular station markers
            ax.scatter(x, y, s=120, c='white', edgecolors='black', linewidth=2, zorder=3)
            # Clean station names
            name = stop.replace('X ROAD', '').replace(' ROAD', '').strip()
            if len(name) > 10:
                name = name[:10]
            ax.text(x, y+0.8, name, ha='center', va='bottom', fontsize=8, 
                   family='Arial', color='black')
    
    # Professional legend
    legend_elements = []
    for route_name, color in colors.items():
        legend_elements.append(plt.Line2D([0], [0], color=color, lw=8, label=route_name))
    
    ax.legend(handles=legend_elements, loc='upper right', fontsize=12, 
             frameon=True, fancybox=False, shadow=False, title='Transit Routes',
             title_fontsize=13)
    
    # Clean modern styling
    ax.set_title('BVRITH Transit Network Map', fontsize=20, fontweight='bold', 
                family='Arial', pad=25, color='#333333')
    ax.axis('off')
    ax.set_aspect('equal')
    
    # Set clean boundaries with proper spacing
    ax.set_xlim(-20, 50)
    ax.set_ylim(-40, 15)
    
    plt.tight_layout()
    plt.savefig('transit_network_map.png', dpi=300, bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    plt.show()

if __name__ == "__main__":
    create_transit_map()
