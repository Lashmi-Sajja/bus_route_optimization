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

# Route 1 stops - extending from college campus
bus1_stops = [
    ("COLLEGE CAMPUS", 12, 7),  # Starting point
    ("HAFEEZPET", 10, 7),
    ("BHASHYAM SCHOOL", 8, 7),
    ("HYDERNAGAR", 6, 7),
    ("CALAVARY TEMPLE", 4, 7),
    ("MIYAPUR X ROAD", 2, 7),
    ("MIYAPUR", 2, 9),  # Bend upward
    ("ALLWYN COLONY X ROAD", 4, 11),
    ("KONDAPUR -RTO", 6, 11),
    ("KONDAPUR", 8, 11),
    ("KOTHAGUDA X ROAD", 10, 11),
    ("CHIREC", 12, 11),
    ("GACHIBOWLI", 14, 11),
    ("KALIMANDIR", 16, 11),
    ("Suncity", 18, 11),
    ("Upperpally Pillar no 175", 20, 11),
    ("LANGAR HOUSE", 22, 11)
]

# Route 2 stops - extending from college campus in different direction
bus2_stops = [
    ("COLLEGE CAMPUS", 12, 7),  # Starting point
    ("MIYAPUR BUS DEPOT", 14, 7),
    ("JP NAGAR", 16, 7),
    ("MIYAPUR", 18, 7),  # Connect to shared MIYAPUR
    ("MIYAPUR ALLWYN COLONY 'X' ROAD", 20, 7),
    ("ASHOK NAGAR", 22, 7),
    ("BEERAMGUDA", 22, 5),  # Bend downward
    ("MUTHANGI", 20, 3),
    ("PATANCHERU", 18, 3),
    ("cococola", 16, 3),
    ("Dmart", 14, 3),
    ("SANGAREDDY X ROAD", 12, 3),
    ("Sangareddy", 10, 3)
]

# Draw Route 1 (Blue Line) - continuous path
print("Drawing Route 1...")
# Horizontal segment from college to MIYAPUR X ROAD
ax.plot([12, 2], [7, 7], color=BLUE, linewidth=8, solid_capstyle='round', zorder=1)
# Vertical bend at MIYAPUR
ax.plot([2, 2], [7, 9], color=BLUE, linewidth=8, solid_capstyle='round', zorder=1)
# Connect MIYAPUR to ALLWYN COLONY X ROAD
ax.plot([2, 4], [9, 11], color=BLUE, linewidth=8, solid_capstyle='round', zorder=1)
# Horizontal segment from ALLWYN COLONY X ROAD to LANGAR HOUSE
ax.plot([4, 22], [11, 11], color=BLUE, linewidth=8, solid_capstyle='round', zorder=1)

# Draw Route 2 (Red Line) - continuous path
print("Drawing Route 2...")
# Horizontal segment from college to ASHOK NAGAR
ax.plot([12, 22], [7, 7], color=RED, linewidth=8, solid_capstyle='round', zorder=1)
# Vertical bend at BEERAMGUDA
ax.plot([22, 22], [7, 5], color=RED, linewidth=8, solid_capstyle='round', zorder=1)
# Diagonal to MUTHANGI
ax.plot([22, 20], [5, 3], color=RED, linewidth=8, solid_capstyle='round', zorder=1)
# Horizontal segment to Sangareddy
ax.plot([20, 10], [3, 3], color=RED, linewidth=8, solid_capstyle='round', zorder=1)

# Function to draw stations
def draw_station(x, y, station_type='regular', size=0.2):
    if station_type == 'interchange':
        circle = plt.Circle((x, y), size*1.5, facecolor=GOLD, edgecolor=BLACK, linewidth=3, zorder=10)
        ax.add_patch(circle)
    else:
        circle = plt.Circle((x, y), size, facecolor=WHITE, edgecolor=BLACK, linewidth=2, zorder=10)
        ax.add_patch(circle)

# Draw all stations
print("Drawing stations...")

# Add Route 1 stations
for name, x, y in bus1_stops:
    if name == "COLLEGE CAMPUS":
        draw_station(x, y, 'interchange')
    else:
        draw_station(x, y, 'regular')

# Add Route 2 stations (avoid duplicates)
for name, x, y in bus2_stops:
    if name not in ["COLLEGE CAMPUS", "MIYAPUR"]:
        draw_station(x, y, 'regular')

# Function to add labels with better spacing
def add_station_label(x, y, text, position='auto'):
    # Clean up text for better display
    display_text = text.replace("'", "").replace('"', '')
    if len(display_text) > 15:
        # Split long names
        words = display_text.split()
        if len(words) > 1:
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
    
    ax.text(x + dx, y + dy, display_text, ha=ha, va=va, fontsize=9, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='gray', alpha=0.9),
            zorder=15)

# Add labels for ALL stations with proper spacing
print("Adding labels...")
# Label all Route 1 stations
for name, x, y in bus1_stops:
    add_station_label(x, y, name, 'auto')

# Label all Route 2 stations (avoid duplicate labels)
for name, x, y in bus2_stops:
    if name not in ["COLLEGE CAMPUS", "MIYAPUR"]:
        add_station_label(x, y, name, 'auto')

# Add route identifiers
ax.text(7, 12, "ROUTE 1", color=BLUE, fontsize=18, fontweight='bold', 
        bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=BLUE, linewidth=2))

ax.text(17, 2, "ROUTE 2", color=RED, fontsize=18, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=RED, linewidth=2))

# Add title
ax.text(12, 14, "OPTIMIZED BUS NETWORK - CONTINUOUS ROUTES", ha='center', va='center', 
        fontsize=26, fontweight='bold', color='black')

# Add legend
legend_elements = [
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=GOLD, 
               markersize=15, markeredgecolor='black', label='Interchange/Hub'),
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=WHITE, 
               markersize=10, markeredgecolor='black', label='Station'),
    plt.Line2D([0], [0], color=BLUE, lw=8, label='Route 1 (Blue Line)'),
    plt.Line2D([0], [0], color=RED, lw=8, label='Route 2 (Red Line)')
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
plt.savefig('metro_network_routes.png', dpi=300, bbox_inches='tight', 
           facecolor='white', edgecolor='none')

plt.show()

print("✅ Continuous metro visualization saved!")
print("- Both routes start from COLLEGE CAMPUS")
print("- Route 1 (Blue): 17 stations with proper bends")
print("- Route 2 (Red): 13 stations with proper bends") 
print("- Improved spacing and continuous lines")
print("- All station names included")
