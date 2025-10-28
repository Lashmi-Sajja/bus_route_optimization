#!/usr/bin/env python3
import json
import matplotlib.pyplot as plt
import numpy as np

def create_correct_tube_map():
    # CORRECT Route 1 data from your output
    route_stops = [
        {'stop': 'BVRITH', 'students': 0},
        {'stop': 'HYDERNAGAR', 'students': 2},
        {'stop': 'BHASHYAM SCHOOL', 'students': 2}, 
        {'stop': 'MIYAPUR X ROAD', 'students': 5},
        {'stop': 'MIYAPUR ALLWYN COLONY \'X\' ROAD', 'students': 2},
        {'stop': 'MIYAPUR', 'students': 1},
        {'stop': 'HAFEEZPET', 'students': 5},
        {'stop': 'KOTHAGUDA X ROAD', 'students': 2},
        {'stop': 'KONDAPUR', 'students': 5},
        {'stop': 'KONDAPUR -RTO', 'students': 3},
        {'stop': 'CALAVARY TEMPLE', 'students': 6},
        {'stop': 'KALIMANDIR', 'students': 2},
        {'stop': 'Suncity', 'students': 2}
    ]
    
    fig, ax = plt.subplots(figsize=(18, 12))
    
    route_color = '#E32017'  # Red
    
    n_stops = len(route_stops)
    x_positions = np.linspace(2, 16, n_stops)
    y_positions = 6 + 1.5 * np.sin(np.linspace(0, np.pi, n_stops))
    
    # Draw route line
    ax.plot(x_positions, y_positions, color=route_color, linewidth=10, 
            solid_capstyle='round', alpha=0.8, zorder=2)
    
    # Draw stops
    for i, (stop, x, y) in enumerate(zip(route_stops, x_positions, y_positions)):
        if stop['stop'] == 'BVRITH':
            circle = plt.Circle((x, y), 0.4, color='white', ec='red', linewidth=4, zorder=4)
            ax.add_patch(circle)
            ax.text(x, y, 'START', ha='center', va='center', fontsize=8, fontweight='bold', zorder=5)
        else:
            circle = plt.Circle((x, y), 0.3, color='white', ec=route_color, linewidth=3, zorder=4)
            ax.add_patch(circle)
        
        # Stop name with smaller font
        stop_name = stop['stop'].replace('_', ' ')
        text_y = y - 1.2 if i % 2 == 0 else y + 1.2
        text_va = 'top' if i % 2 == 0 else 'bottom'
        
        ax.text(x, text_y, stop_name, ha='center', va=text_va, 
               fontsize=7, fontweight='bold', rotation=0,
               bbox=dict(boxstyle="round,pad=0.2", facecolor='white', alpha=0.9, edgecolor=route_color))
        
        # Correct student count
        if stop['students'] > 0:
            badge_y = y + 0.6 if i % 2 == 0 else y - 0.6
            badge = plt.Circle((x, badge_y), 0.25, color='#FF4444', zorder=5)
            ax.add_patch(badge)
            ax.text(x, badge_y, str(stop['students']), ha='center', va='center', 
                   fontsize=9, fontweight='bold', color='white', zorder=6)
    
    # Route info moved up
    info_text = f"🚌 Route_1\n"
    info_text += f"👥 Students: 35/35\n"
    info_text += f"⏱️ Before: 110 min\n"
    info_text += f"⏱️ After: 66 min\n"
    info_text += f"💾 Saved: 44 min"
    
    ax.text(1, 10, info_text, ha='left', va='top', fontsize=11, fontweight='bold',
           bbox=dict(boxstyle="round,pad=0.5", facecolor=route_color, alpha=0.15, edgecolor=route_color))
    
    ax.set_title(f"CORRECT ROUTE MAP - Route_1", fontsize=16, fontweight='bold', pad=20)
    
    ax.set_xlim(0, 18)
    ax.set_ylim(2, 11)
    ax.set_aspect('equal')
    ax.axis('off')
    
    plt.tight_layout()
    return fig

fig = create_correct_tube_map()
plt.savefig('correct_route_1.png', dpi=300, bbox_inches='tight')
plt.show()
