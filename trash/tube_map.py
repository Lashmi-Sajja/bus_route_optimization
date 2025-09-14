import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# Define metro lines with sequential stations
lines = {
    'Red': ['Miyapur', 'Miyapur X Road', 'JNTU', 'KPHB', 'Kukatpally', 'Moosapet', 
            'Erragadda', 'SR Nagar', 'Ameerpet', 'Punjagutta', 'Khairatabad X Road', 
            'Lakdikapul', 'Assembly', 'Nampally', 'Malakpet', 'Dilsukhnagar', 'L.B. Nagar'],
    
    'Blue': ['Nagole', 'Uppal depot', 'Tarnaka', 'Moulali', 'Secunderabad', 'Paradise', 
             'Begumpet', 'Ameerpet', 'Yusufguda', 'Jubilee Hills Check Post', 'Hitech', 
             'Raidurg', 'Gachibowli'],
    
    'Green': ['Kompally', 'Jeedimetla', 'Balanagar', 'Bowenpally', 'Secunderabad West', 
              'Musheerabad', 'RTC X Road', 'Narayanaguda', 'Sultan Bazaar', 'MGBS'],
    
    'Orange': ['Beeramguda', 'BHEL (LIG)', 'Lingampally (BHEL Gate)', 'Chandanagar', 
               'Madinaguda (My Home)', 'Hafeezpet', 'Miyapur Allwyn Colony', 'Miyapur'],
    
    'Brown': ['Pragathi Nagar', 'Pragathi Nagar Kaman', 'Bharat Petrol Bunk', 'JNTU', 
              'KPHB 6th Phase', 'Kukatpally', 'Balanagar (IDPL)', 'Moosapet']
}

colors = {'Red': '#E32017', 'Blue': '#003688', 'Green': '#00782A', 
          'Orange': '#EE7C0E', 'Brown': '#B36305'}

# Create figure
fig, ax = plt.subplots(figsize=(20, 14))
ax.set_facecolor('#f8f8f8')

# Define schematic positions for each line
line_paths = {
    'Red': [(i*1.2, 6) for i in range(17)],
    'Blue': [(2 + i*1.1, 4) for i in range(13)],
    'Green': [(1 + i*1.3, 8) for i in range(10)],
    'Orange': [(3 + i*1.4, 2) for i in range(8)],
    'Brown': [(4 + i*1.2, 10) for i in range(8)]
}

# Store all station positions for interchange detection
all_stations = {}

# Draw each line
for line, stations in lines.items():
    positions = line_paths[line]
    color = colors[line]
    
    # Draw line segments
    for i in range(len(positions) - 1):
        x1, y1 = positions[i]
        x2, y2 = positions[i + 1]
        ax.plot([x1, x2], [y1, y2], color=color, linewidth=8, solid_capstyle='round', zorder=1)
    
    # Draw stations
    for i, (station, (x, y)) in enumerate(zip(stations, positions)):
        # Store position for interchange detection
        if station in all_stations:
            all_stations[station].append((x, y, line))
        else:
            all_stations[station] = [(x, y, line)]
        
        # Draw station circle
        circle = plt.Circle((x, y), 0.15, color='white', ec='black', linewidth=2, zorder=3)
        ax.add_patch(circle)

# Highlight interchange stations
interchange_stations = {k: v for k, v in all_stations.items() if len(v) > 1}

for station, positions in interchange_stations.items():
    # Use first position for the interchange marker
    x, y, _ = positions[0]
    # Draw larger circle for interchange
    circle = plt.Circle((x, y), 0.25, color='white', ec='black', linewidth=4, zorder=4)
    ax.add_patch(circle)
    # Add interchange symbol
    ax.plot(x, y, 'o', color='red', markersize=8, zorder=5)

# Add station labels
for station, positions in all_stations.items():
    x, y, line = positions[0]  # Use first occurrence for label position
    
    # Adjust label position to avoid overlap
    offset_y = -0.4 if line in ['Red', 'Blue'] else 0.4
    
    ax.text(x, y + offset_y, station, ha='center', va='center', fontsize=7, 
            fontweight='bold', rotation=0,
            bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.9, edgecolor='none'))

# Add line labels at the start of each line
line_starts = {'Red': (0, 6), 'Blue': (2, 4), 'Green': (1, 8), 'Orange': (3, 2), 'Brown': (4, 10)}
for line, (x, y) in line_starts.items():
    ax.text(x - 0.8, y, f'{line}\nLine', ha='center', va='center', fontsize=10, 
            fontweight='bold', color=colors[line],
            bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=colors[line], linewidth=2))

# Add legend
legend_elements = [patches.Patch(color=color, label=f'{line} Line') 
                  for line, color in colors.items()]
ax.legend(handles=legend_elements, loc='upper right', fontsize=12, frameon=True, fancybox=True)

# Add interchange legend
ax.text(18, 1, 'Interchange\nStations', ha='center', va='center', fontsize=10, fontweight='bold')
circle = plt.Circle((18, 0.3), 0.25, color='white', ec='black', linewidth=4)
ax.add_patch(circle)
ax.plot(18, 0.3, 'o', color='red', markersize=8)

ax.set_xlim(-2, 22)
ax.set_ylim(-1, 12)
ax.set_title('Hyderabad Metro Network - Tube Map Style', fontsize=24, fontweight='bold', pad=30)
ax.axis('off')

plt.tight_layout()
plt.savefig('/home/aps/bus_optimisation/tube_map.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.show()

# Print interchange stations
print("Interchange Stations:")
for station, positions in interchange_stations.items():
    lines_at_station = [pos[2] for pos in positions]
    print(f"  {station}: {', '.join(lines_at_station)}")
