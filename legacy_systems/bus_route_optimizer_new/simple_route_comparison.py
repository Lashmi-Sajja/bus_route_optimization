#!/usr/bin/env python3
import json
import matplotlib.pyplot as plt
import numpy as np

def load_data():
    with open('optimization_results.json', 'r') as f:
        optimized = json.load(f)
    with open('optimization_results.json.backup', 'r') as f:
        original = json.load(f)
    with open('travel_matrix.json', 'r') as f:
        matrix = json.load(f)
    return optimized, original, matrix

def calc_time(stops, matrix):
    total = 0
    for i in range(len(stops) - 1):
        try:
            from_idx = matrix['locations'].index(stops[i]['stop'])
            to_idx = matrix['locations'].index(stops[i + 1]['stop'])
            total += matrix['distance_matrix'][from_idx][to_idx]
        except:
            total += 600
    return total / 60

def show_comparison(route_num):
    opt, orig, matrix = load_data()
    
    opt_route = opt['routes'][route_num]
    orig_route = orig['routes'][route_num]
    
    opt_time = calc_time(opt_route['stops'], matrix)
    orig_time = calc_time(orig_route['stops'], matrix)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 8))
    
    # Original route
    orig_stops = [s['stop'] for s in orig_route['stops']]
    y_pos = range(len(orig_stops))
    ax1.barh(y_pos, [1]*len(orig_stops), color='red', alpha=0.7)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([s.replace('_', ' ') for s in orig_stops], fontsize=8)
    ax1.set_title(f'BEFORE: {orig_time:.0f} min', fontsize=14, color='red')
    
    # Optimized route  
    opt_stops = [s['stop'] for s in opt_route['stops']]
    y_pos = range(len(opt_stops))
    ax2.barh(y_pos, [1]*len(opt_stops), color='green', alpha=0.7)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([s.replace('_', ' ') for s in opt_stops], fontsize=8)
    ax2.set_title(f'AFTER: {opt_time:.0f} min', fontsize=14, color='green')
    
    plt.suptitle(f'{opt_route["bus_id"]} - Saved: {orig_time-opt_time:.0f} min', fontsize=16)
    plt.tight_layout()
    plt.savefig(f'route_{route_num+1}_comparison.png', dpi=200, bbox_inches='tight')
    plt.show()

# Show menu
opt, _, _ = load_data()
print("Routes:")
for i, r in enumerate(opt['routes']):
    print(f"{i+1}. {r['bus_id']}")

choice = int(input("Select route: ")) - 1
show_comparison(choice)
