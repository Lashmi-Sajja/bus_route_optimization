import matplotlib.pyplot as plt
import json

# Load route data
with open('route_data_3.json', 'r') as f:
    data3 = json.load(f)
with open('route_data_4.json', 'r') as f:
    data4 = json.load(f)

route3_stops = data3['routes']['route_3']['stops']
route4_stops = data4['routes']['route_4']['stops']

# Create figure
fig, ax = plt.subplots(figsize=(32, 16))

# Central hub - College Campus
hub_x, hub_y = 0, 8
ax.scatter(hub_x, hub_y, c='darkslategray', s=500, zorder=4, edgecolors='black', linewidth=3)
ax.text(hub_x, hub_y+3, 'COLLEGE CAMPUS', ha='center', va='bottom', fontsize=14, 
        fontweight='bold', bbox=dict(boxstyle="round,pad=0.5", facecolor="yellow", alpha=0.9))

# Route 3 - Green line (going right from hub, upper track)
y3 = hub_y + 2
spacing = 7
for i, stop in enumerate(route3_stops[1:], 1):  # Skip first stop (College Campus)
    x = i * spacing
    ax.scatter(x, y3, c='lightgreen', s=250, zorder=3, edgecolors='black', linewidth=2)
    
    # Connect with lines
    if i == 1:
        ax.plot([hub_x, x], [hub_y, y3], 'green', linewidth=8, alpha=0.8)
    else:
        ax.plot([x-spacing, x], [y3, y3], 'green', linewidth=8, alpha=0.8)
    
    # Add stop names above the line
    ax.text(x, y3+4, stop, ha='center', va='bottom', fontsize=10, 
            fontweight='bold', rotation=90, 
            bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgreen", alpha=0.9))

# Route 4 - Blue line (going right from hub, lower track)
y4 = hub_y - 2
for i, stop in enumerate(route4_stops[1:], 1):  # Skip first stop (College Campus)
    x = i * spacing
    ax.scatter(x, y4, c='lightblue', s=250, zorder=3, edgecolors='black', linewidth=2)
    
    # Connect with lines
    if i == 1:
        ax.plot([hub_x, x], [hub_y, y4], 'blue', linewidth=8, alpha=0.8)
    else:
        ax.plot([x-spacing, x], [y4, y4], 'blue', linewidth=8, alpha=0.8)
    
    # Add stop names below the line
    ax.text(x, y4-4, stop, ha='center', va='top', fontsize=10, 
            fontweight='bold', rotation=90,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.9))

# Add route labels
max_route_length = max(len(route3_stops), len(route4_stops))
ax.text(max_route_length*spacing + 5, y3, 'Route 3', fontsize=22, fontweight='bold', color='green', va='center')
ax.text(max_route_length*spacing + 5, y4, 'Route 4', fontsize=22, fontweight='bold', color='blue', va='center')

# Create legend
legend_elements = [
    plt.Line2D([0], [0], color='green', lw=8, label='Route 3'),
    plt.Line2D([0], [0], color='blue', lw=8, label='Route 4'),
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='darkslategray', 
               markersize=16, label='Central Hub (College Campus)')
]

ax.legend(handles=legend_elements, loc='upper right', title='Tube Map Legend', fontsize=14)

# Set title
ax.set_title('Bus Network Tube Map - Routes 3 & 4\nStarting from College Campus Hub', fontsize=26, fontweight='bold', pad=60)

# Set limits and remove axes
max_x = max_route_length * spacing
ax.set_xlim(-5, max_x + 15)
ax.set_ylim(-10, 20)
ax.axis('off')

plt.tight_layout()
plt.savefig('tube_map_routes_34.png', dpi=300, bbox_inches='tight')
plt.show()
