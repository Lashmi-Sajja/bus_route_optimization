#!/usr/bin/env python3
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
import os

def load_data():
    """Load all required data"""
    with open('optimization_results.json', 'r') as f:
        optimized_data = json.load(f)
    
    with open('optimization_results.json.backup', 'r') as f:
        original_data = json.load(f)
    
    with open('travel_matrix.json', 'r') as f:
        matrix_data = json.load(f)
    
    student_df = pd.read_csv('student_data.csv')
    
    return optimized_data, original_data, matrix_data, student_df

def calculate_route_time(stops, matrix_data):
    """Calculate total time for a route"""
    locations = matrix_data['locations']
    distance_matrix = matrix_data['distance_matrix']
    
    total_time = 0
    for i in range(len(stops) - 1):
        from_stop = stops[i]['stop']
        to_stop = stops[i + 1]['stop']
        
        try:
            from_idx = locations.index(from_stop)
            to_idx = locations.index(to_stop)
            total_time += distance_matrix[from_idx][to_idx]
        except ValueError:
            total_time += 600
    
    return total_time / 60

def get_students_for_stop(student_df, route_num, stop_name):
    """Get students boarding at a specific stop"""
    stop_key = stop_name.upper().replace("'", "").replace('"', '')
    route_students = student_df[student_df['route'] == route_num]
    
    exact_match = route_students[route_students['halt'].str.upper() == stop_key]
    if not exact_match.empty:
        return exact_match[['name', 'roll_no']].to_dict('records')
    
    first_word = stop_key.split()[0] if stop_key.split() else stop_key
    partial_match = route_students[
        route_students['halt'].str.upper().str.contains(first_word, case=False, na=False, regex=False)
    ]
    
    return partial_match[['name', 'roll_no']].to_dict('records')

def create_tube_map(route_data, route_index, matrix_data, is_optimized=True):
    """Create tube map visualization"""
    active_stops = [stop for stop in route_data['stops'] if stop['students'] > 0 or stop['stop'] == 'BVRITH']
    
    if len(active_stops) < 2:
        print(f"⚠️  Route {route_data['bus_id']} has insufficient stops")
        return None
    
    fig, ax = plt.subplots(figsize=(16, 10))
    
    # Colors
    colors = ['#E32017', '#0019A8', '#FFD320', '#00A166', '#F386A1', 
              '#9B0058', '#000000', '#8F9155', '#FF6600', '#84B817']
    route_color = colors[route_index % len(colors)]
    
    # Positions
    n_stops = len(active_stops)
    x_positions = np.linspace(2, 14, n_stops)
    y_positions = 5 + 1.5 * np.sin(np.linspace(0, np.pi, n_stops))
    
    # Draw route line
    ax.plot(x_positions, y_positions, color=route_color, linewidth=10, 
            solid_capstyle='round', alpha=0.8, zorder=2)
    
    # Draw stops
    for i, (stop, x, y) in enumerate(zip(active_stops, x_positions, y_positions)):
        if stop['stop'] == 'BVRITH':
            circle = plt.Circle((x, y), 0.4, color='white', ec='red', linewidth=4, zorder=4)
            ax.add_patch(circle)
            ax.text(x, y, '🏫', ha='center', va='center', fontsize=18, zorder=5)
        else:
            circle = plt.Circle((x, y), 0.3, color='white', ec=route_color, linewidth=3, zorder=4)
            ax.add_patch(circle)
        
        # Stop name
        stop_name = stop['stop'].replace('_', ' ')
        text_y = y - 1.0 if i % 2 == 0 else y + 1.0
        text_va = 'top' if i % 2 == 0 else 'bottom'
        
        ax.text(x, text_y, stop_name, ha='center', va=text_va, 
               fontsize=10, fontweight='bold', rotation=0,
               bbox=dict(boxstyle="round,pad=0.2", facecolor='white', alpha=0.9))
        
        # Student count
        if stop['students'] > 0:
            badge_y = y + 0.6 if i % 2 == 0 else y - 0.6
            badge = plt.Circle((x, badge_y), 0.25, color='#FF4444', zorder=5)
            ax.add_patch(badge)
            ax.text(x, badge_y, str(stop['students']), ha='center', va='center', 
                   fontsize=9, fontweight='bold', color='white', zorder=6)
    
    # Route info
    route_time = calculate_route_time(route_data['stops'], matrix_data)
    capacity = route_data.get('bus_capacity', 50)
    utilization = (route_data['students_served'] / capacity) * 100
    
    info_text = f"🚌 {route_data['bus_id']}\n"
    info_text += f"👥 Students: {route_data['students_served']}/{capacity} ({utilization:.0f}%)\n"
    info_text += f"⏱️ Time: {route_time:.0f} minutes\n"
    info_text += f"🛑 Stops: {len([s for s in active_stops if s['students'] > 0])}"
    
    ax.text(1, 8, info_text, ha='left', va='top', fontsize=12, fontweight='bold',
           bbox=dict(boxstyle="round,pad=0.5", facecolor=route_color, alpha=0.1))
    
    # Title
    status = "OPTIMIZED" if is_optimized else "ORIGINAL"
    ax.set_title(f"{status} ROUTE MAP - {route_data['bus_id']}", 
                fontsize=16, fontweight='bold', pad=20)
    
    ax.set_xlim(0, 16)
    ax.set_ylim(2, 10)
    ax.set_aspect('equal')
    ax.axis('off')
    
    plt.tight_layout()
    return fig

def show_route_menu(optimized_data):
    """Show route selection menu"""
    print("\n🚌 ENHANCED ROUTE VISUALIZER")
    print("=" * 60)
    print("📋 Available Routes:")
    
    for i, route in enumerate(optimized_data['routes'], 1):
        print(f"   {i:2d}. {route['bus_id']} - {route['students_served']} students")
    
    print(f"   {len(optimized_data['routes'])+1:2d}. Show Comparison Report")
    print("    0. Exit")
    
    while True:
        try:
            choice = int(input("\n🎯 Select option: "))
            if choice == 0:
                return None
            elif choice <= len(optimized_data['routes']):
                return choice - 1
            elif choice == len(optimized_data['routes']) + 1:
                return 'report'
            else:
                print("❌ Invalid choice.")
        except ValueError:
            print("❌ Please enter a valid number.")

def show_route_details(route_index, optimized_data, original_data, matrix_data, student_df):
    """Show detailed route analysis"""
    route = optimized_data['routes'][route_index]
    
    # Create and show tube map
    fig = create_tube_map(route, route_index, matrix_data, True)
    if fig:
        plt.show()
        
        # Save tube map
        filename = f"tube_map_{route['bus_id']}.png"
        fig.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"💾 Tube map saved as: {filename}")
    
    # Calculate times
    optimized_time = calculate_route_time(route['stops'], matrix_data)
    original_time = 0
    if route_index < len(original_data['routes']):
        original_time = calculate_route_time(original_data['routes'][route_index]['stops'], matrix_data)
    
    time_saved = original_time - optimized_time
    
    print(f"\n📊 ROUTE ANALYSIS - {route['bus_id']}")
    print("=" * 50)
    print(f"⏱️  TIME COMPARISON:")
    print(f"   Before: {original_time:.0f} minutes")
    print(f"   After:  {optimized_time:.0f} minutes")
    print(f"   Saved:  {time_saved:.0f} minutes ({(time_saved/original_time*100):.1f}% reduction)")
    
    print(f"\n👥 STUDENT BOARDING DETAILS:")
    active_stops = [stop for stop in route['stops'] if stop['students'] > 0]
    
    for stop in active_stops:
        students_list = get_students_for_stop(student_df, route_index + 1, stop['stop'])
        print(f"\n📍 {stop['stop']} ({stop['students']} students):")
        for student in students_list:
            print(f"   • {student['name']} ({student['roll_no']})")
    
    input("\n📱 Press Enter to continue...")

def generate_comparison_report(optimized_data, original_data, matrix_data):
    """Generate comprehensive comparison report"""
    print("\n📊 OPTIMIZATION COMPARISON REPORT")
    print("=" * 80)
    
    current_time = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
    print(f"📅 Generated on: {current_time}")
    print("=" * 80)
    
    # Calculate totals
    optimized_total = sum(calculate_route_time(route['stops'], matrix_data) for route in optimized_data['routes'])
    original_total = sum(calculate_route_time(route['stops'], matrix_data) for route in original_data['routes'])
    total_saved = original_total - optimized_total
    
    print(f"\n🎯 OVERALL SUMMARY:")
    print(f"   Total Routes: {len(optimized_data['routes'])}")
    print(f"   Total Students: {optimized_data['summary']['total_students_served']}")
    print(f"   Original Total Time: {original_total:.0f} minutes ({original_total/60:.1f} hours)")
    print(f"   Optimized Total Time: {optimized_total:.0f} minutes ({optimized_total/60:.1f} hours)")
    print(f"   Total Time Saved: {total_saved:.0f} minutes ({total_saved/60:.1f} hours)")
    print(f"   Efficiency Gain: {(total_saved/original_total*100):.1f}%")
    
    print(f"\n📋 DETAILED ROUTE COMPARISON:")
    print("-" * 80)
    print(f"{'Route':<12} {'Students':<10} {'Before':<10} {'After':<10} {'Saved':<10} {'% Saved':<10}")
    print("-" * 80)
    
    report_data = []
    for i, route in enumerate(optimized_data['routes']):
        optimized_time = calculate_route_time(route['stops'], matrix_data)
        original_time = 0
        if i < len(original_data['routes']):
            original_time = calculate_route_time(original_data['routes'][i]['stops'], matrix_data)
        
        time_saved = original_time - optimized_time
        percent_saved = (time_saved / original_time * 100) if original_time > 0 else 0
        
        print(f"{route['bus_id']:<12} {route['students_served']:<10} {original_time:<10.0f} {optimized_time:<10.0f} {time_saved:<10.0f} {percent_saved:<10.1f}%")
        
        report_data.append({
            'Route': route['bus_id'],
            'Students': route['students_served'],
            'Original_Time_Minutes': original_time,
            'Optimized_Time_Minutes': optimized_time,
            'Time_Saved_Minutes': time_saved,
            'Percent_Improvement': percent_saved
        })
    
    # Save detailed report
    df = pd.DataFrame(report_data)
    df.to_csv('detailed_optimization_comparison.csv', index=False)
    print(f"\n💾 Detailed report saved to: detailed_optimization_comparison.csv")
    
    input("\n📱 Press Enter to continue...")

def main():
    """Main application"""
    try:
        optimized_data, original_data, matrix_data, student_df = load_data()
        
        while True:
            choice = show_route_menu(optimized_data)
            
            if choice is None:
                print("\n👋 Thank you for using the Enhanced Route Visualizer!")
                break
            elif choice == 'report':
                generate_comparison_report(optimized_data, original_data, matrix_data)
            else:
                show_route_details(choice, optimized_data, original_data, matrix_data, student_df)
                
    except FileNotFoundError as e:
        print(f"❌ Error: Required file not found - {e}")
        print("Please ensure all data files are present in the current directory.")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()
