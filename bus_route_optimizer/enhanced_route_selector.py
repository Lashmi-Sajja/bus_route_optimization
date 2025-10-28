#!/usr/bin/env python3
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def get_students_for_stop(student_df, route_num, stop_name):
    stop_key = stop_name.upper().replace("'", "").replace('"', '')
    route_students = student_df[student_df['route'] == route_num]
    
    exact_match = route_students[route_students['halt'].str.upper() == stop_key]
    if not exact_match.empty:
        return len(exact_match)
    
    first_word = stop_key.split()[0] if stop_key.split() else stop_key
    partial_match = route_students[
        route_students['halt'].str.upper().str.contains(first_word, case=False, na=False, regex=False)
    ]
    return len(partial_match)

def create_route_map(route_num):
    with open('optimized_existing_routes.json', 'r') as f:
        optimized_data = json.load(f)
    with open('optimization_results.json.backup', 'r') as f:
        original_data = json.load(f)
    with open('travel_matrix.json', 'r') as f:
        matrix_data = json.load(f)
    
    route_index = route_num - 1
    route_data = optimized_data['routes'][route_index]
    
    active_stops = [{'stop': 'BVRITH', 'students': 0}]
    student_df = pd.read_csv('student_data.csv')
    
    for stop in route_data['stops']:
        if stop['students'] > 0:
            actual_count = get_students_for_stop(student_df, route_num, stop['stop'])
            active_stops.append({'stop': stop['stop'], 'students': actual_count})
    
    fig, ax = plt.subplots(figsize=(18, 12))
    
    colors = ['#E32017', '#0019A8', '#FFD320', '#00A166', '#F386A1', 
              '#9B0058', '#000000', '#8F9155', '#FF6600', '#84B817']
    route_color = colors[route_index % len(colors)]
    
    n_stops = len(active_stops)
    x_positions = np.linspace(2, 16, n_stops)
    y_positions = 6 + 1.5 * np.sin(np.linspace(0, np.pi, n_stops))
    
    ax.plot(x_positions, y_positions, color=route_color, linewidth=10, 
            solid_capstyle='round', alpha=0.8, zorder=2)
    
    for i, (stop, x, y) in enumerate(zip(active_stops, x_positions, y_positions)):
        if stop['stop'] == 'BVRITH':
            circle = plt.Circle((x, y), 0.4, color='white', ec='red', linewidth=4, zorder=4)
            ax.add_patch(circle)
            ax.text(x, y, 'START', ha='center', va='center', fontsize=8, fontweight='bold', zorder=5)
        else:
            circle = plt.Circle((x, y), 0.3, color='white', ec=route_color, linewidth=3, zorder=4)
            ax.add_patch(circle)
        
        stop_name = stop['stop'].replace('_', ' ')
        text_y = y - 1.2 if i % 2 == 0 else y + 1.2
        text_va = 'top' if i % 2 == 0 else 'bottom'
        
        ax.text(x, text_y, stop_name, ha='center', va=text_va, 
               fontsize=7, fontweight='bold', rotation=0,
               bbox=dict(boxstyle="round,pad=0.2", facecolor='white', alpha=0.9, edgecolor=route_color))
        
        if stop['students'] > 0:
            badge_y = y + 0.6 if i % 2 == 0 else y - 0.6
            badge = plt.Circle((x, badge_y), 0.25, color='#FF4444', zorder=5)
            ax.add_patch(badge)
            ax.text(x, badge_y, str(stop['students']), ha='center', va='center', 
                   fontsize=9, fontweight='bold', color='white', zorder=6)
    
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
    
    optimized_time = calc_time(route_data['stops'], matrix_data)
    original_time = calc_time(original_data['routes'][route_index]['stops'], matrix_data)
    time_saved = original_time - optimized_time
    
    info_text = f"Route_{route_num}\n"
    info_text += f"Students: {route_data['students_served']}\n"
    info_text += f"Before: {original_time:.0f} min\n"
    info_text += f"After: {optimized_time:.0f} min\n"
    info_text += f"Saved: {time_saved:.0f} min"
    
    ax.text(1, 10, info_text, ha='left', va='top', fontsize=11, fontweight='bold',
           bbox=dict(boxstyle="round,pad=0.5", facecolor=route_color, alpha=0.15, edgecolor=route_color))
    
    ax.set_title(f"ROUTE MAP - Route_{route_num}", fontsize=16, fontweight='bold', pad=20)
    ax.set_xlim(0, 18)
    ax.set_ylim(2, 11)
    ax.set_aspect('equal')
    ax.axis('off')
    plt.tight_layout()
    
    filename = f"selected_route_{route_num}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"💾 Route {route_num} map saved as: {filename}")
    plt.show()

def show_comparison_report():
    with open('optimized_existing_routes.json', 'r') as f:
        optimized_data = json.load(f)
    with open('optimization_results.json.backup', 'r') as f:
        original_data = json.load(f)
    with open('travel_matrix.json', 'r') as f:
        matrix_data = json.load(f)
    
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
    
    print("\n📊 OPTIMIZATION COMPARISON REPORT")
    print("=" * 80)
    print(f"{'Route':<12} {'Students':<10} {'Before':<10} {'After':<10} {'Saved':<10} {'% Saved':<10}")
    print("-" * 80)
    
    for i, route in enumerate(optimized_data['routes']):
        optimized_time = calc_time(route['stops'], matrix_data)
        original_time = calc_time(original_data['routes'][i]['stops'], matrix_data)
        time_saved = original_time - optimized_time
        percent_saved = (time_saved / original_time * 100) if original_time > 0 else 0
        
        print(f"Route_{i+1:<7} {route['students_served']:<10} {original_time:<10.0f} {optimized_time:<10.0f} {time_saved:<10.0f} {percent_saved:<10.1f}%")

def main():
    with open('optimized_existing_routes.json', 'r') as f:
        optimized_data = json.load(f)
    
    while True:
        print("\n🚌 ENHANCED ROUTE VISUALIZER")
        print("=" * 60)
        print("📋 Available Routes:")
        
        for i, route in enumerate(optimized_data['routes'], 1):
            print(f"   {i:2d}. Route_{i} - {route['students_served']} students")
        
        print(f"   {len(optimized_data['routes'])+1:2d}. Show Comparison Report")
        print("    0. Exit")
        
        try:
            choice = int(input("\n🎯 Select option: "))
            
            if choice == 0:
                print("\n👋 Thank you for using the Enhanced Route Visualizer!")
                break
            elif choice <= len(optimized_data['routes']):
                create_route_map(choice)
            elif choice == len(optimized_data['routes']) + 1:
                show_comparison_report()
                input("\n📱 Press Enter to continue...")
            else:
                print("❌ Invalid choice.")
        except ValueError:
            print("❌ Please enter a valid number.")
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break

if __name__ == "__main__":
    main()
