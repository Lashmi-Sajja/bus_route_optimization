import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# Create the tube map with explicit figure settings
plt.style.use('default')
fig, ax = plt.subplots(figsize=(20, 12), dpi=100)
fig.patch.set_facecolor('white')
ax.set_facecolor('#F8F8F8')

# Set fixed axis limits
ax.set_xlim(-1, 21)
ax.set_ylim(-1, 13)

# Define colors
BLUE = '#003f7f'
GREEN = '#007a33'
GOLD = '#FFD700'
RED = '#DC143C'
WHITE = '#FFFFFF'
BLACK = '#000000'

# Route 1 coordinates (Blue Line) - simplified layout
route_1_stations = [
    ("COLLEGE CAMPUS", 1, 6),
    ("V V NAGAR", 2.5, 6), 
    ("BHASHYAM SCH", 4, 6),
    ("ALLWYN X ROAD", 5.5, 6),
    ("Allwyn Ph1", 7, 6),
    ("PJR Statue", 8.5, 6),
    ("Papi Reddy", 10, 6),
    ("Sanjaypuri", 11.5, 6),
    ("Girinagar", 13, 6),
    ("GANDHI NAGAR", 14.5, 6),
    ("APHB Colony", 16, 6),
    ("HAL", 17, 6),
    ("IDPL NTR", 18, 6),
    ("BOWENPALLY", 18, 7),
    ("TADBUND", 18, 8),
    ("PARADISE", 18, 9),
    ("PATNY", 17, 9),
    ("Sangeeth", 16, 9),
    ("METTUGUDA", 15, 9),
    ("Tarnaka", 14, 9),
    ("Lalapet", 13, 9),
    ("MOULALI", 12, 9),
    ("KUSHAY DEPOT", 11, 9)
]

# Route 6 coordinates (Green Line)
route_6_stations = [
    ("COLLEGE CAMPUS", 1, 6),
    ("JNTU", 2, 5),
    ("KUKATPALLY", 3, 4),
    ("BHARATH NGR", 4, 3),
    ("ERRAGADDA", 5, 3),
    ("SANATH CHALLA", 6.5, 3),
    ("SANATH NAGAR", 8, 3),
    ("BALKAMPET", 9.5, 3),
    ("Greenland", 11, 3),
    ("KHAIRATHABAD", 12.5, 3),
    ("KING KOTI", 14, 3),
    ("NALGONDA", 15.5, 3),
    ("Musharambagh", 17, 3),
    ("KOTHAPET", 18, 3),
    ("DILSUKHNAGAR", 18, 2),
    ("Astalaxmi", 18, 1),
    ("LB NGR X ROAD", 17, 1),
    ("L.B.Nagar", 16, 1),
    ("SAGAR X ROAD", 15, 1)
]

# Draw Route 1 (Blue Line) with straight segments
print("Drawing Route 1...")
# Horizontal segment (College to IDPL)
ax.plot([1, 18], [6, 6], color=BLUE, linewidth=8, solid_capstyle='round', zorder=1)
# Vertical segment (IDPL to PARADISE) 
ax.plot([18, 18], [6, 9], color=BLUE, linewidth=8, solid_capstyle='round', zorder=1)
# Horizontal segment (PARADISE to KUSHAY)
ax.plot([18, 11], [9, 9], color=BLUE, linewidth=8, solid_capstyle='round', zorder=1)

# Draw Route 6 (Green Line) with straight segments
print("Drawing Route 6...")
# Diagonal segment (College to BHARATH NGR)
ax.plot([1, 4], [6, 3], color=GREEN, linewidth=8, solid_capstyle='round', zorder=1)
# Horizontal segment (BHARATH NGR to KOTHAPET)
ax.plot([4, 18], [3, 3], color=GREEN, linewidth=8, solid_capstyle='round', zorder=1)
# Vertical segment (KOTHAPET to SAGAR)
ax.plot([18, 15], [3, 1], color=GREEN, linewidth=8, solid_capstyle='round', zorder=1)

# Function to draw stations
def draw_station(x, y, station_type='regular', size=0.15):
    if station_type == 'interchange':
        circle = plt.Circle((x, y), size*1.5, facecolor=GOLD, edgecolor=BLACK, linewidth=3, zorder=10)
        ax.add_patch(circle)
    elif station_type == 'terminal':
        circle = plt.Circle((x, y), size*1.2, facecolor=RED, edgecolor=BLACK, linewidth=2, zorder=10)
        ax.add_patch(circle)
    else:
        circle = plt.Circle((x, y), size, facecolor=WHITE, edgecolor=BLACK, linewidth=2, zorder=10)
        ax.add_patch(circle)

# Draw all stations
print("Drawing stations...")
all_stations = set()

# Add Route 1 stations
for name, x, y in route_1_stations:
    all_stations.add((name, x, y))
    if name == "COLLEGE CAMPUS":
        draw_station(x, y, 'interchange')
    elif name == "KUSHAY DEPOT":
        draw_station(x, y, 'terminal')
    else:
        draw_station(x, y, 'regular')

# Add Route 6 stations (avoid duplicates)
for name, x, y in route_6_stations:
    if name != "COLLEGE CAMPUS":
        all_stations.add((name, x, y))
        if name == "SAGAR X ROAD":
            draw_station(x, y, 'terminal')
        else:
            draw_station(x, y, 'regular')

# Function to add labels
def add_station_label(x, y, text, position='auto'):
    # Determine label position automatically if not specified
    if position == 'auto':
        if y > 6:
            position = 'top'
        elif y < 6:
            position = 'bottom'
        else:
            if x < 10:
                position = 'bottom'
            else:
                position = 'top'
    
    # Set alignment and offset based on position
    if position == 'top':
        va, ha, dy, dx = 'bottom', 'center', 0.3, 0
    elif position == 'bottom':
        va, ha, dy, dx = 'top', 'center', -0.3, 0
    elif position == 'right':
        va, ha, dy, dx = 'center', 'left', 0, 0.3
    elif position == 'left':
        va, ha, dy, dx = 'center', 'right', 0, -0.3
    else:
        va, ha, dy, dx = 'center', 'center', 0, 0
    
    # Add text with background
    ax.text(x + dx, y + dy, text, ha=ha, va=va, fontsize=9, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='gray', alpha=0.9),
            zorder=15)

# Add labels for ALL stations
print("Adding labels...")
# Label all Route 1 stations
for name, x, y in route_1_stations:
    add_station_label(x, y, name, 'auto')

# Label all Route 6 stations (avoid duplicate COLLEGE CAMPUS)
for name, x, y in route_6_stations:
    if name != "COLLEGE CAMPUS":
        add_station_label(x, y, name, 'auto')

# Add route identifiers
ax.text(9, 7, "ROUTE 1", color=BLUE, fontsize=16, fontweight='bold', 
        bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=BLUE, linewidth=2))

ax.text(9, 2, "ROUTE 6", color=GREEN, fontsize=16, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=GREEN, linewidth=2))

# Add title
ax.text(10, 12, "COLLEGE TRANSPORT NETWORK", ha='center', va='center', 
        fontsize=24, fontweight='bold', color='black')

# Add legend
legend_elements = [
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=GOLD, 
               markersize=12, markeredgecolor='black', label='Interchange'),
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=RED, 
               markersize=10, markeredgecolor='black', label='Terminal'),
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=WHITE, 
               markersize=8, markeredgecolor='black', label='Station'),
    plt.Line2D([0], [0], color=BLUE, lw=6, label='Route 1 → Kushay Depot'),
    plt.Line2D([0], [0], color=GREEN, lw=6, label='Route 6 → Sagar X Road')
]

ax.legend(handles=legend_elements, loc='upper right', bbox_to_anchor=(0.98, 0.95),
          frameon=True, fancybox=True, shadow=True, fontsize=12)

# Final plot settings
ax.set_aspect('equal')
ax.axis('off')
ax.margins(0.05)

plt.tight_layout()

# Save with high quality
print("Saving plot...")
plt.savefig('college_tube_map.png', dpi=300, bbox_inches='tight', 
           facecolor='white', edgecolor='none')
plt.savefig('college_tube_map.pdf', bbox_inches='tight', 
           facecolor='white', edgecolor='none')

# Show the plot
plt.show()

print("Tube map created successfully!")
print("- Route 1 (Blue): 23 stations")
print("- Route 6 (Green): 19 stations") 
print("- Clean geometric design")
print("- Color-coded routes and stations")
