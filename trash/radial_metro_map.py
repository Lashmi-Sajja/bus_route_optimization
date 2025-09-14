import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# Define metro lines from college (assuming JNTU is the college)
lines = {
    'Red_West': ['JNTU', 'Miyapur X Road', 'Miyapur'],
    'Red_East': ['JNTU', 'KPHB', 'Kukatpally', 'Moosapet', 'Erragadda', 'SR Nagar', 
                 'Ameerpet', 'Punjagutta', 'Khairatabad X Road', 'Lakdikapul', 
                 'Assembly', 'Nampally', 'Malakpet', 'Dilsukhnagar', 'L.B. Nagar'],
    
    'Blue_North': ['JNTU', 'Paradise', 'Secunderabad', 'Moulali', 'Tarnaka', 
                   'Uppal depot', 'Nagole'],
    'Blue_South': ['JNTU', 'Ameerpet', 'Begumpet', 'Yusufguda', 'Jubilee Hills Check Post', 
                   'Hitech', 'Raidurg', 'Gachibowli'],
    
    'Green': ['JNTU', 'Balanagar', 'Jeedimetla', 'Kompally'],
    'Green_South': ['JNTU', 'Secunderabad West', 'Musheerabad', 'RTC X Road', 
                    'Narayanaguda', 'Sultan Bazaar', 'MGBS'],
    
    'Orange': ['JNTU', 'Chandanagar', 'Lingampally (BHEL Gate)', 'BHEL (LIG)', 'Beeramguda'],
    'Orange_East': ['JNTU', 'Madinaguda (My Home)', 'Hafeezpet', 'Miyapur Allwyn Colony', 'Miyapur'],
    
    'Brown_North': ['JNTU', 'Bharat Petrol Bunk', 'Pragathi Nagar Kaman', 'Pragathi Nagar'],
    'Brown_South': ['JNTU', 'KPHB 6th Phase', 'Kukatpally', 'Balanagar (IDPL)', 'Moosapet']
}

colors = {'Red': '#E32017', 'Blue': '#003688', 'Green': '#00782A', 
          'Orange': '#EE7C0E', 'Brown': '#B36305'}

# Create figure
fig, ax = plt.subplots(figsize=(16, 16))
ax.set_facecolor('white')

# Center position for college (JNTU)
center = (0, 0)

# Define angles for each line (in radians)
angles = {
    'Red_West': np.pi, 'Red_East': 0,
    'Blue_North': np.pi/2, 'Blue_South': -np.pi/2,
    'Green': 2*np.pi/3, 'Green_South': -2*np.pi/3,
    'Orange': 5*np.pi/6, 'Orange_East': -5*np.pi/6,
    'Brown_North': np.pi/3, 'Brown_South': -np.pi/3
}

# Draw each line
for line_name, stations in lines.items():
    line_color = colors[line_name.split('_')[0]]
    angle = angles[line_name]
    
    # Calculate positions along the line
    for i, station in enumerate(stations):
        distance = i * 1.5  # Distance from center
        x = center[0] + distance * np.cos(angle)
        y = center[1] + distance * np.sin(angle)
        
        # Draw line segment
        if i > 0:
            prev_x = center[0] + (i-1) * 1.5 * np.cos(angle)
            prev_y = center[1] + (i-1) * 1.5 * np.sin(angle)
            ax.plot([prev_x, x], [prev_y, y], color=line_color, linewidth=6, solid_capstyle='round')
        
        # Draw station
        if station == 'JNTU':  # College center
            circle = plt.Circle((x, y), 0.3, color='gold', ec='black', linewidth=3, zorder=5)
        else:
            circle = plt.Circle((x, y), 0.15, color='white', ec='black', linewidth=2, zorder=3)
        ax.add_patch(circle)
        
        # Add station label
        label_offset = 0.4
        label_x = x + label_offset * np.cos(angle + np.pi/2)
        label_y = y + label_offset * np.sin(angle + np.pi/2)
        
        ax.text(label_x, label_y, station, ha='center', va='center', fontsize=8, 
                fontweight='bold', bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.8))

# Add college label
ax.text(0, -0.6, 'JNTU College\n(Hub)', ha='center', va='top', fontsize=12, 
        fontweight='bold', color='darkred')

# Add legend
legend_elements = [patches.Patch(color=color, label=f'{line} Line') 
                  for line, color in colors.items()]
ax.legend(handles=legend_elements, loc='upper right', fontsize=10)

ax.set_xlim(-12, 12)
ax.set_ylim(-12, 12)
ax.set_aspect('equal')
ax.set_title('Hyderabad Metro Network - Radial Map from JNTU College', 
             fontsize=18, fontweight='bold', pad=20)
ax.axis('off')

plt.tight_layout()
plt.savefig('/home/aps/bus_optimisation/radial_metro_map.png', dpi=300, bbox_inches='tight')
plt.show()
