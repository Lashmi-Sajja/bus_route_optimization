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
    
    # Find common nodes between routes
    all_stops = {}
    for route_name, route_data in routes.items():
        for stop in route_data['stops']:
            if stop not in all_stops:
                all_stops[stop] = []
            all_stops[stop].append(route_name)
    
    common_nodes = {stop: routes_list for stop, routes_list in all_stops.items() if len(routes_list) > 1}
    
    pos = {'BVRITH': (-15, 10)}
    
    # All routes start by going right, then branch based on common nodes
    
    # Route 1 (Red) - Goes right, then continues right
    stops = routes['Route 1']['stops']
    for i, stop in enumerate(stops[1:], 1):
        if stop in common_nodes:
            pos[stop] = (-15 + i * 4, 10)  # Stay on main horizontal line
        else:
            pos[stop] = (-15 + i * 4, 10)
    
    # Route 2 (Blue) - Goes right, then down (close to Route 1 due to common nodes)
    stops = routes['Route 2']['stops']
    for i, stop in enumerate(stops[1:], 1):
        if i <= 3:  # First few stops go right
            pos[stop] = (-15 + i * 4, 8)  # Close to Route 1
        else:  # Then branch down
            pos[stop] = (-15 + 3 * 4, 8 - (i-3) * 3)
    
    # Route 11 (Green) - Goes right, then branches away (fewer common nodes)
    stops = routes['Route 11']['stops']
    for i, stop in enumerate(stops[1:], 1):
        if i <= 2:  # First stops go right
            pos[stop] = (-15 + i * 4, 6)  # Further from other routes
        else:  # Then branch down-right
            pos[stop] = (-15 + 2 * 4 + (i-2) * 2, 6 - (i-2) * 2)
    
    # Route 12 (Purple) - Goes right, then branches far away (no common nodes)
    stops = routes['Route 12']['stops']
    for i, stop in enumerate(stops[1:], 1):
        if i <= 2:  # First stops go right
            pos[stop] = (-15 + i * 4, 4)  # Farthest from other routes
        else:  # Then branch down
            pos[stop] = (-15 + 2 * 4, 4 - (i-2) * 3)
    
    # Draw route lines with direction changes at common nodes
    for route_name, route_data in routes.items():
        stops = route_data['stops']
        color = colors[route_name]
        
        for i in range(len(stops)-1):
            x1, y1 = pos[stops[i]]
            x2, y2 = pos[stops[i+1]]
            
            # Add direction change for common nodes
            if stops[i+1] in common_nodes:
                # Create a slight bend before common node
                mid_x = x1 + (x2 - x1) * 0.7
                mid_y = y1 + (y2 - y1) * 0.7
                ax.plot([x1, mid_x], [y1, mid_y], color=color, linewidth=4, zorder=1)
                ax.plot([mid_x, x2], [mid_y, y2], color=color, linewidth=4, zorder=1)
            else:
                ax.plot([x1, x2], [y1, y2], color=color, linewidth=4, zorder=1)
    
    # Draw stations with special marking for common nodes
    for i, (stop, (x, y)) in enumerate(pos.items()):
        if stop == 'BVRITH':
            ax.scatter(x, y, s=400, c='white', edgecolors='black', linewidth=4, zorder=3)
            ax.text(x, y-1.5, 'BVRITH', ha='center', va='top', fontsize=12, 
                   fontweight='bold', family='Arial')
        elif stop in common_nodes:
            # Larger nodes for common stations
            ax.scatter(x, y, s=180, c='yellow', edgecolors='black', linewidth=3, zorder=3)
            name = stop.replace('X ROAD', '').replace(' ROAD', '').strip()
            if len(name) > 8:
                name = name[:8]
            # Alternate label positions to avoid overlap
            if i % 2 == 0:  # Even index - labels below
                ax.text(x, y-1.5, name, ha='center', va='top', fontsize=7, 
                       family='Arial', color='black', fontweight='bold')
            else:  # Odd index - labels above
                ax.text(x, y+1.5, name, ha='center', va='bottom', fontsize=7, 
                       family='Arial', color='black', fontweight='bold')
        else:
            ax.scatter(x, y, s=120, c='white', edgecolors='black', linewidth=2, zorder=3)
            name = stop.replace('X ROAD', '').replace(' ROAD', '').strip()
            if len(name) > 8:
                name = name[:8]
            # Alternate label positions to avoid overlap
            if i % 2 == 0:  # Even index - labels below
                ax.text(x, y-1.2, name, ha='center', va='top', fontsize=7, 
                       family='Arial', color='black')
            else:  # Odd index - labels above
                ax.text(x, y+1.2, name, ha='center', va='bottom', fontsize=7, 
                       family='Arial', color='black')
    
    # Professional legend
    legend_elements = []
    for route_name, color in colors.items():
        legend_elements.append(plt.Line2D([0], [0], color=color, lw=6, label=route_name))
    
    # Add common nodes to legend
    legend_elements.append(plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='yellow', 
                                    markersize=10, markeredgecolor='black', markeredgewidth=2, 
                                    label='Common Stations', linestyle='None'))
    
    ax.legend(handles=legend_elements, loc='upper right', fontsize=12, 
             frameon=True, fancybox=False, shadow=False, title='Transit Routes',
             title_fontsize=13)
    
    ax.set_title('BVRITH Transit Network Map', fontsize=20, fontweight='bold', 
                family='Arial', pad=25, color='#333333')
    ax.axis('off')
    ax.set_aspect('equal')
    
    ax.set_xlim(-20, 60)
    ax.set_ylim(-50, 15)
    
    plt.tight_layout()
    plt.savefig('transit_network_map.png', dpi=300, bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    plt.show()

if __name__ == "__main__":
    create_transit_map()
