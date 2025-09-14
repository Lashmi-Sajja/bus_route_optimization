import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# Create the tube map with explicit figure settings
plt.style.use('default')
fig, ax = plt.subplots(figsize=(24, 16), dpi=100)
fig.patch.set_facecolor('white')
ax.set_facecolor('#F8F8F8')

# Set fixed axis limits
ax.set_xlim(-2, 25)
ax.set_ylim(-2, 15)

# Define colors
BLUE = '#003f7f'
RED = '#DC143C'
GOLD = '#FFD700'
WHITE = '#FFFFFF'
BLACK = '#000000'

# COLLEGE CAMPUS as common starting point
college_campus = (12, 7)

# Route 1 stops - starting from college campus (reverse order from the list)
route1_stops = [
    ("COLLEGE CAMPUS", 12, 7),  # Starting point
    ("nizampet", 10, 7),
    ("HMT Hills", 8, 7),
    ("Bharat petrolbunk(pragathi Ngr)", 6, 7),
    ("samsung showroom", 4, 7),
    ("PRAGATI NAGAR", 2, 7),
    ("3 Monkeys circle (pragathi nagar)", 2, 9),  # Bend upward
    ("elephant circle", 4, 11),
    ("kakatiya hills", 6, 11),
    ("chef bakers(pragathi nagar)", 8, 11),
    ("LEVEN PHARMACY(pragathi ngr)", 10, 11),
    ("DEVENDRA NAGAR", 12, 11),
    ("GAJULARAMARAM", 14, 11),
    ("agra sweets gajularamaram", 16, 11),
    ("USHA MULLAPUDI ARCH", 18, 11),
    ("SHAPUR(WATERTANK)", 20, 11),
    ("QUTHBULLAPUR X ROAD", 22, 11),
    ("CHINTAL", 22, 13),  # Bend upward
    ("GANESH NAGAR (CHINTAL)", 20, 13)
]

# Route 2 stops - starting from college campus (reverse order from the list)
route2_stops = [
    ("COLLEGE CAMPUS", 12, 7),  # Starting point
    ("NIZAMPET X ROAD", 14, 7),
    ("JNTU", 16, 7),
    ("USHA MULLAPUDI ARCH", 18, 7),  # Shared with Route 1
    ("HUDA Park", 20, 7),
    ("Montessori School", 22, 7),
    ("Y JUNCTION & KUKATPALLY METRO", 22, 5),  # Bend downward
    ("Balanagar (Ferozguda)", 20, 3),
    ("Surya Temple Road", 18, 3),
    ("TIRUMALGIRI", 16, 3),
    ("Neredmet X Roads", 14, 3),
    ("NEREDMET OLD POLICE STN", 12, 3),
    ("VINAYAK NAGAR (NEREDMET)", 10, 3),
    ("Krupa complex", 8, 3),
    ("ANANDBHAG", 6, 3),
    ("Vani nagar", 4, 3),
    ("Anutex", 2, 3),
    ("MALKAJGIRI", 0, 3)
]

# Draw Route 1 (Blue Line) - continuous path
print("Drawing Route 1...")
# Horizontal segment from college to PRAGATI NAGAR
ax.plot([12, 2], [7, 7], color=BLUE, linewidth=8, solid_capstyle='round', zorder=1)
# Vertical bend at 3 Monkeys circle
ax.plot([2, 2], [7, 9], color=BLUE, linewidth=8, solid_capstyle='round', zorder=1)
# Connect to upper horizontal line
ax.plot([2, 4], [9, 11], color=BLUE, linewidth=8, solid_capstyle='round', zorder=1)
# Horizontal segment to QUTHBULLAPUR X ROAD
ax.plot([4, 22], [11, 11], color=BLUE, linewidth=8, solid_capstyle='round', zorder=1)
# Vertical bend to GANESH NAGAR
ax.plot([22, 22], [11, 13], color=BLUE, linewidth=8, solid_capstyle='round', zorder=1)
# Final segment to GANESH NAGAR
ax.plot([22, 20], [13, 13], color=BLUE, linewidth=8, solid_capstyle='round', zorder=1)

# Draw Route 2 (Red Line) - continuous path
print("Drawing Route 2...")
# Horizontal segment from college to Montessori School
ax.plot([12, 22], [7, 7], color=RED, linewidth=8, solid_capstyle='round', zorder=1)
# Vertical bend at Y JUNCTION
ax.plot([22, 22], [7, 5], color=RED, linewidth=8, solid_capstyle='round', zorder=1)
# Diagonal to Balanagar
ax.plot([22, 20], [5, 3], color=RED, linewidth=8, solid_capstyle='round', zorder=1)
# Horizontal segment to MALKAJGIRI
ax.plot([20, 0], [3, 3], color=RED, linewidth=8, solid_capstyle='round', zorder=1)

# Function to draw stations
def draw_station(x, y, station_type='regular', size=0.2):
    if station_type == 'interchange':
        circle = plt.Circle((x, y), size*1.5, facecolor=GOLD, edgecolor=BLACK, linewidth=3, zorder=10)
        ax.add_patch(circle)
    elif station_type == 'shared':
        circle = plt.Circle((x, y), size*1.2, facecolor='orange', edgecolor=BLACK, linewidth=2, zorder=10)
        ax.add_patch(circle)
    else:
        circle = plt.Circle((x, y), size, facecolor=WHITE, edgecolor=BLACK, linewidth=2, zorder=10)
        ax.add_patch(circle)

# Draw all stations
print("Drawing stations...")

# Add Route 1 stations
for name, x, y in route1_stops:
    if name == "COLLEGE CAMPUS":
        draw_station(x, y, 'interchange')
    elif name == "USHA MULLAPUDI ARCH":
        draw_station(x, y, 'shared')
    else:
        draw_station(x, y, 'regular')

# Add Route 2 stations (avoid duplicates)
for name, x, y in route2_stops:
    if name not in ["COLLEGE CAMPUS", "USHA MULLAPUDI ARCH"]:
        draw_station(x, y, 'regular')

# Function to add labels with better spacing
def add_station_label(x, y, text, position='auto'):
    # Clean up text for better display
    display_text = text.replace("(", "\n(").replace("&", "&\n")
    if len(display_text) > 20:
        # Split long names
        words = display_text.split()
        if len(words) > 2:
            mid = len(words) // 2
            display_text = ' '.join(words[:mid]) + '\n' + ' '.join(words[mid:])
    
    if position == 'auto':
        if y > 8:
            position = 'top'
        elif y < 6:
            position = 'bottom'
        else:
            position = 'bottom'
    
    if position == 'top':
        va, ha, dy, dx = 'bottom', 'center', 0.4, 0
    elif position == 'bottom':
        va, ha, dy, dx = 'top', 'center', -0.4, 0
    elif position == 'right':
        va, ha, dy, dx = 'center', 'left', 0, 0.4
    elif position == 'left':
        va, ha, dy, dx = 'center', 'right', 0, -0.4
    else:
        va, ha, dy, dx = 'center', 'center', 0, 0
    
    ax.text(x + dx, y + dy, display_text, ha=ha, va=va, fontsize=8, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor='gray', alpha=0.9),
            zorder=15)

# Add labels for ALL stations with proper spacing
print("Adding labels...")
# Label all Route 1 stations
for name, x, y in route1_stops:
    add_station_label(x, y, name, 'auto')

# Label all Route 2 stations (avoid duplicate labels)
for name, x, y in route2_stops:
    if name not in ["COLLEGE CAMPUS", "USHA MULLAPUDI ARCH"]:
        add_station_label(x, y, name, 'auto')

# Add route identifiers
ax.text(7, 12, "ROUTE 11", color=BLUE, fontsize=18, fontweight='bold', 
        bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=BLUE, linewidth=2))

ax.text(10, 2, "ROUTE 12", color=RED, fontsize=18, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=RED, linewidth=2))

# Add title
ax.text(12, 14, "NEW BUS NETWORK - METRO STYLE", ha='center', va='center', 
        fontsize=26, fontweight='bold', color='black')

# Add legend
legend_elements = [
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=GOLD, 
               markersize=15, markeredgecolor='black', label='Hub (College Campus)'),
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='orange', 
               markersize=12, markeredgecolor='black', label='Shared Stop'),
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=WHITE, 
               markersize=10, markeredgecolor='black', label='Station'),
    plt.Line2D([0], [0], color=BLUE, lw=8, label='Route 11 (Blue Line)'),
    plt.Line2D([0], [0], color=RED, lw=8, label='Route 12 (Red Line)')
]

ax.legend(handles=legend_elements, loc='upper right', bbox_to_anchor=(0.98, 0.95),
          frameon=True, fancybox=True, shadow=True, fontsize=14)

# Final plot settings
ax.set_aspect('equal')
ax.axis('off')
ax.margins(0.02)

plt.tight_layout()

# Save with high quality
print("Saving plot...")
plt.savefig('new_metro_network_routes.png', dpi=300, bbox_inches='tight', 
           facecolor='white', edgecolor='none')

plt.show()

print("✅ New metro visualization saved!")
print("- Both routes start from COLLEGE CAMPUS")
print("- Route 1 (Blue): 19 stations")
print("- Route 2 (Red): 18 stations") 
print("- Shared stop: USHA MULLAPUDI ARCH")
print("- All station names included with proper spacing")
