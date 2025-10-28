#!/usr/bin/env python3
import json
import matplotlib.pyplot as plt
import numpy as np

# Load data
with open('optimized_existing_routes.json', 'r') as f:
    data = json.load(f)

route = data['routes'][0]  # Route 1
stops = [s for s in route['stops'] if s['students'] > 0]
stops.insert(0, {'stop': 'BVRITH', 'students': 0})

fig, ax = plt.subplots(figsize=(20, 15))

# Positions - vertical layout to avoid overlap
n = len(stops)
y_pos = np.linspace(1, 14, n)
x_pos = [10] * n

# Draw line
ax.plot(x_pos, y_pos, 'r-', linewidth=8, alpha=0.7)

# Draw stops
for i, (stop, x, y) in enumerate(zip(stops, x_pos, y_pos)):
    # Circle
    color = 'red' if stop['stop'] == 'BVRITH' else 'blue'
    ax.scatter(x, y, s=300, c=color, zorder=3)
    
    # Stop name - positioned to the side
    name = stop['stop'].replace('_', ' ')
    ax.text(x + 2, y, name, fontsize=12, fontweight='bold', va='center')
    
    # Student count
    if stop['students'] > 0:
        ax.text(x - 2, y, str(stop['students']), fontsize=11, fontweight='bold', 
                ha='center', va='center', 
                bbox=dict(boxstyle="circle", facecolor='yellow'))

ax.set_title(f"Route {route['bus_id']} - All Stop Names Visible", fontsize=16, fontweight='bold')
ax.set_xlim(5, 25)
ax.set_ylim(0, 15)
ax.axis('off')

plt.tight_layout()
plt.savefig('simple_route_1.png', dpi=300, bbox_inches='tight')
plt.show()
