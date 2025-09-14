#!/usr/bin/env python3
"""
Route 11 Tube Map Visualization using NetworkX
"""

import networkx as nx
import matplotlib.pyplot as plt
from collections import Counter

# Student data
student_data = [
    {"name": "PRATAPAGIRI SRI PREGNA SARMA", "halt": "GANESH NAGAR (CHINTAL)"},
    {"name": "Jangili Sri Ranga Jahnavi", "halt": "CHINTAL"},
    {"name": "Tandra Pooja Sresta", "halt": "GAJULARAMARAM"},
    {"name": "BANKAPALLI AKSHAYA", "halt": "GANESH NAGAR (CHINTAL)"},
    {"name": "Chigullarevu Chaitra Lakshmi", "halt": "LEVEN PHARMACY(pragathi ngr)"},
    {"name": "UPPU SAI MAHI VARSHITHA", "halt": "GANESH NAGAR (CHINTAL)"},
    {"name": "VADTHYA ANUSHA", "halt": "GAJULARAMARAM"},
    {"name": "Cherukumalli Nikhitha", "halt": "PRAGATI NAGAR"},
    {"name": "PENTA MOHANA", "halt": "elephant circle"},
    {"name": "Ganta Divya Sri", "halt": "agra sweets gajularamaram"},
    {"name": "Urjitha Parvathi Koppada", "halt": "LEVEN PHARMACY(pragathi ngr)"},
    {"name": "ADAPA KAVYA SREE", "halt": "agra sweets gajularamaram"},
    {"name": "DURGAPOLU SHRAVANI", "halt": "CHINTAL"},
    {"name": "BAILKAMMARA PRANITHA", "halt": "agra sweets gajularamaram"},
    {"name": "ALAMURU SAI SUCHARITHA", "halt": "CHINTAL"},
    {"name": "MULUKURU DHEDEEPYA KEERTHANA", "halt": "GANESH NAGAR (CHINTAL)"},
    {"name": "GORLA MADHAVI", "halt": "GAJULARAMARAM"},
    {"name": "GANGUMOLU KALYANI", "halt": "agra sweets gajularamaram"},
    {"name": "REDDIBATHUNI MEENAKSHI REDDY", "halt": "elephant circle"},
    {"name": "MURAPAKA HIRANMAI AKSHARA", "halt": "agra sweets gajularamaram"},
    {"name": "YEROLU SHERLY LEONA", "halt": "CHINTAL"},
    {"name": "ADAPA SREE VARSHITHA", "halt": "HMT Hills"},
    {"name": "VADDUL RAMYA", "halt": "GAJULARAMARAM"},
    {"name": "MEKALA SOWJANYA", "halt": "agra sweets gajularamaram"},
    {"name": "ABBURI NISHA CHOWDARY", "halt": "LEVEN PHARMACY(pragathi ngr)"},
    {"name": "KURUSETTI VENNELA", "halt": "agra sweets gajularamaram"},
    {"name": "DEVULAPALLI SHREYA KASHYAP", "halt": "elephant circle"},
    {"name": "JANGA AASHIKA", "halt": "HMT Hills"},
    {"name": "SAJJA PALLAVI SHRUTHI", "halt": "PRAGATI NAGAR"},
    {"name": "V. SHAKUNTALA", "halt": "CHINTAL"},
    {"name": "MANTRI HASINI", "halt": "GANESH NAGAR (CHINTAL)"},
    {"name": "MANGAPURAM VEEKSHA REDDY", "halt": "HMT Hills"},
    {"name": "BUDITHI SRI SAI MADHULALITHA", "halt": "GANESH NAGAR (CHINTAL)"},
    {"name": "AANANDHARAJ KIRUTHIKA", "halt": "GANESH NAGAR (CHINTAL)"},
    {"name": "D S K MANOGNYA", "halt": "GAJULARAMARAM"},
    {"name": "KSHEERASAGAR BASHITHA", "halt": "agra sweets gajularamaram"},
    {"name": "BOPPANA SRI NEHA", "halt": "LEVEN PHARMACY(pragathi ngr)"},
    {"name": "KATRAVULAPALI SANTOSHI NAGA SRUTHI", "halt": "kakatiya hills"},
    {"name": "KODALI PAVANI", "halt": "LEVEN PHARMACY(pragathi ngr)"},
    {"name": "Guduru Sri sai dhathri SRI SAI DHATHRI GUDURU", "halt": "Bharat petrolbunk(pragathi Ngr)"},
    {"name": "JAMI LEIGHNA", "halt": "HMT Hills"},
    {"name": "ADIFA SANIYA", "halt": "GAJULARAMARAM"},
    {"name": "MANTRAMURTHY SAI NEHAL", "halt": "elephant circle"},
    {"name": "Paturi Deekshitha Sai", "halt": "3 Monkeys circle (pragathi nagar)"},
    {"name": "Anshu Bonagiri", "halt": "GAJULARAMARAM"},
    {"name": "Maryam Fatima", "halt": "GAJULARAMARAM"},
    {"name": "KHANDAVALLI Pranathi", "halt": "elephant circle"},
    {"name": "Baddi Thanaswi", "halt": "GAJULARAMARAM"},
    {"name": "Sania Iqbal", "halt": "GAJULARAMARAM"},
    {"name": "Gadiraju Rishitha", "halt": "chef bakers(pragathi nagar)"},
    {"name": "JILLELA SRINIDHI", "halt": "GANESH NAGAR (CHINTAL)"}
]

# Route stops
route_stops = [
    "BVRITH", "nizampet", "HMT Hills", "Bharat petrolbunk(pragathi Ngr)",
    "samsung showroom", "PRAGATI NAGAR", "3 Monkeys circle (pragathi nagar)",
    "elephant circle", "kakatiya hills", "chef bakers(pragathi nagar)",
    "LEVEN PHARMACY(pragathi ngr)", "DEVENDRA NAGAR", "GAJULARAMARAM",
    "agra sweets gajularamaram", "USHA MULLAPUDI ARCH", "SHAPUR(WATERTANK)",
    "QUTHBULLAPUR X ROAD", "CHINTAL", "GANESH NAGAR (CHINTAL)"
]

def create_tube_map():
    """Create London Underground style tube map"""
    
    # Count students per halt
    halt_counts = Counter([student['halt'] for student in student_data])
    
    # Create graph
    G = nx.Graph()
    
    # Add nodes
    for stop in route_stops:
        student_count = halt_counts.get(stop, 0)
        G.add_node(stop, students=student_count)
    
    # Add edges (route connections)
    for i in range(len(route_stops) - 1):
        G.add_edge(route_stops[i], route_stops[i + 1])
    
    # Create tube map layout
    plt.figure(figsize=(16, 10))
    
    # Position nodes in tube map style (horizontal with curves)
    pos = {}
    for i, stop in enumerate(route_stops):
        # Create curved path like London Underground
        x = i * 2
        y = 2 * (i % 3) - 2  # Create zigzag pattern
        pos[stop] = (x, y)
    
    # Draw route line (thick like tube map)
    nx.draw_networkx_edges(G, pos, edge_color='#0019A8', width=8, alpha=0.8)
    
    # Draw stations
    node_colors = []
    node_sizes = []
    
    for stop in route_stops:
        student_count = halt_counts.get(stop, 0)
        if student_count == 0:
            node_colors.append('#CCCCCC')  # Gray for empty stations
            node_sizes.append(300)
        else:
            node_colors.append('#E32017')  # Red for active stations
            node_sizes.append(300 + student_count * 50)  # Size based on students
    
    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=node_sizes, 
                          edgecolors='white', linewidths=2)
    
    # Add station labels
    labels = {}
    for stop in route_stops:
        student_count = halt_counts.get(stop, 0)
        # Shorten long names
        short_name = stop.replace('(pragathi nagar)', '').replace('(pragathi Ngr)', '').replace('(CHINTAL)', '')
        if len(short_name) > 15:
            short_name = short_name[:12] + '...'
        labels[stop] = f"{short_name}\n({student_count})"
    
    nx.draw_networkx_labels(G, pos, labels, font_size=8, font_weight='bold')
    
    # Style like London Underground
    plt.title("Route 11 - BVRITH to GANESH NAGAR (CHINTAL)\nTube Map Style", 
              fontsize=20, fontweight='bold', color='#0019A8', pad=20)
    
    # Add legend
    legend_elements = [
        plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='#E32017', 
                   markersize=12, label='Active Station (with students)'),
        plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='#CCCCCC', 
                   markersize=12, label='Empty Station'),
        plt.Line2D([0], [0], color='#0019A8', linewidth=8, label='Route 11 Line'),
    ]
    plt.legend(handles=legend_elements, loc='upper right', fontsize=12)
    
    # Add route info
    total_students = sum(halt_counts.get(stop, 0) for stop in route_stops)
    active_stations = len([s for s in route_stops if halt_counts.get(s, 0) > 0])
    
    info_text = f"Total Students: {total_students}\nActive Stations: {active_stations}/{len(route_stops)}\nRoute Length: {len(route_stops)} stops"
    plt.text(0.02, 0.98, info_text, transform=plt.gca().transAxes, 
             fontsize=12, verticalalignment='top', 
             bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    plt.axis('off')
    plt.tight_layout()
    
    # Save the map
    plt.savefig('route11_tubemap.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("🚇 Tube map created and saved as 'route11_tubemap.png'")
    print(f"📊 Route serves {total_students} students across {active_stations} active stations")

if __name__ == "__main__":
    create_tube_map()
