import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

plt.style.use('default')
fig, ax = plt.subplots(figsize=(20, 12), dpi=100)
fig.patch.set_facecolor('white')
ax.set_facecolor('#F8F8F8')

ax.set_xlim(-2, 22)
ax.set_ylim(-2, 12)

BLUE = '#003f7f'
RED = '#DC143C'
WHITE = '#FFFFFF'
BLACK = '#000000'

# Central hub coordinates
central_hub = (10, 6)

# Route stations radiating from central hub
route1_stations = [
    ("AGAR", 2, 8),
    ("SAINIKPURI", 4, 8),
    ("CENTRAL HUB", 10, 6),
    ("KOMPALLY", 16, 8),
    ("BACHUPALLY", 18, 8)
]

route2_stations = [
    ("THAPET", 2, 4),
    ("NALGONDA", 4, 4),
    ("CENTRAL HUB", 10, 6),
    ("KUKATPALLY", 16, 4),
    ("JNTU", 18, 4)
]

# Draw route lines connecting through central hub
ax.plot([2, 10], [8, 6], color=BLUE, linewidth=6, solid_capstyle='round', zorder=1)
ax.plot([10, 18], [6, 8], color=BLUE, linewidth=6, solid_capstyle='round', zorder=1)
ax.plot([2, 10], [4, 6], color=RED, linewidth=6, solid_capstyle='round', zorder=1)
ax.plot([10, 18], [6, 4], color=RED, linewidth=6, solid_capstyle='round', zorder=1)

# Function to draw stations
def draw_station(x, y, size=0.2, station_type='regular'):
    if station_type == 'hub':
        circle = plt.Circle((x, y), size*2, facecolor="gold", alpha=0.9, 
                          edgecolor='black', linewidth=2, zorder=10)
    else:
        circle = plt.Circle((x, y), size, facecolor=WHITE, 
                          edgecolor=BLACK, linewidth=2, zorder=10)
    ax.add_patch(circle)

# Draw central hub
draw_station(central_hub[0], central_hub[1], station_type='hub')

# Draw route stations
for name, x, y in route1_stations:
    if name != "CENTRAL HUB":
        draw_station(x, y)

for name, x, y in route2_stations:
    if name != "CENTRAL HUB":
        draw_station(x, y)

# Add labels
for name, x, y in route1_stations:
    if name == "CENTRAL HUB":
        ax.text(x, y-0.8, name, ha='center', va='top', fontsize=12, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor="gold", alpha=0.9, edgecolor='black'))
    else:
        ax.text(x, y-0.5, name, ha='center', va='top', fontsize=9, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.9, edgecolor='black'))

for name, x, y in route2_stations:
    if name != "CENTRAL HUB":
        ax.text(x, y-0.5, name, ha='center', va='top', fontsize=9, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.9, edgecolor='black'))

ax.text(10, 10, "CENTRAL HUB NETWORK", ha='center', va='center', 
        fontsize=24, fontweight='bold', color='black')

# Legend with central hub
legend_elements = [
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor="gold", 
               markersize=15, markeredgecolor='black', linewidth=2, label='Central Hub'),
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=WHITE, 
               markersize=10, markeredgecolor='black', linewidth=2, label='Station'),
    plt.Line2D([0], [0], color=BLUE, lw=6, label='Route 1'),
    plt.Line2D([0], [0], color=RED, lw=6, label='Route 2')
]

ax.legend(handles=legend_elements, loc='upper right', 
          fancybox=True, shadow=True, fontsize=12)

ax.set_aspect('equal')
ax.axis('off')
plt.tight_layout()

plt.savefig('central_hub_network.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.show()

print("✅ Central hub network created with black edgecolor, linewidth=2")
