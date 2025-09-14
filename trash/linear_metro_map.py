import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# Define metro lines with stations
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
fig, ax = plt.subplots(figsize=(20, 12))
ax.set_facecolor('white')

# Position lines vertically with spacing
y_positions = {'Red': 8, 'Blue': 6, 'Green': 4, 'Orange': 2, 'Brown': 0}
station_positions = {}

# Draw each line
for line, stations in lines.items():
    y = y_positions[line]
    x_positions = np.linspace(0, 18, len(stations))
    
    # Draw line
    ax.plot(x_positions, [y] * len(stations), color=colors[line], linewidth=8, solid_capstyle='round')
    
    # Draw stations and labels
    for i, (x, station) in enumerate(zip(x_positions, stations)):
        # Store position for interchange detection
        if station in station_positions:
            station_positions[station].append((x, y))
        else:
            station_positions[station] = [(x, y)]
        
        # Draw station circle
        circle = plt.Circle((x, y), 0.15, color='white', ec='black', linewidth=2, zorder=3)
        ax.add_patch(circle)
        
        # Add station label
        ax.text(x, y-0.5, station, ha='center', va='top', fontsize=8, 
                rotation=45, fontweight='bold')

# Highlight interchange stations
for station, positions in station_positions.items():
    if len(positions) > 1:
        for x, y in positions:
            circle = plt.Circle((x, y), 0.2, color='yellow', ec='black', linewidth=3, zorder=4)
            ax.add_patch(circle)

# Add line labels
for line, y in y_positions.items():
    ax.text(-1, y, f'{line} Line', ha='right', va='center', fontsize=12, 
            fontweight='bold', color=colors[line])

# Add legend
legend_elements = [patches.Patch(color=color, label=f'{line} Line') 
                  for line, color in colors.items()]
ax.legend(handles=legend_elements, loc='upper right', fontsize=10)

ax.set_xlim(-2, 19)
ax.set_ylim(-2, 10)
ax.set_title('Hyderabad Metro Network - Linear Map', fontsize=20, fontweight='bold', pad=20)
ax.axis('off')

plt.tight_layout()
plt.savefig('/home/aps/bus_optimisation/linear_metro_map.png', dpi=300, bbox_inches='tight')
plt.show()
