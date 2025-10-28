#!/usr/bin/env python3
"""
Enhanced Bus Route Visualization System Demo
============================================

This script demonstrates the complete visualization system with:
1. Tube map generation for individual routes
2. Interactive route selection
3. Before/after optimization comparison
4. Detailed student boarding information
5. Time savings analysis

Usage: uv run python demo_visualization_system.py
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
import os

def load_data():
    """Load all required data files"""
    print("📊 Loading optimization data...")
    
    with open('optimization_results.json', 'r') as f:
        optimized_data = json.load(f)
    
    with open('optimization_results.json.backup', 'r') as f:
        original_data = json.load(f)
    
    with open('travel_matrix.json', 'r') as f:
        matrix_data = json.load(f)
    
    student_df = pd.read_csv('student_data.csv')
    
    print(f"✅ Data loaded successfully!")
    print(f"   - Routes: {len(optimized_data['routes'])}")
    print(f"   - Students: {optimized_data['summary']['total_students_served']}")
    print(f"   - Stops: {len(matrix_data['locations'])}")
    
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

def create_tube_map_demo(route_data, route_index, matrix_data, title_prefix=""):
    """Create a demonstration tube map"""
    active_stops = [stop for stop in route_data['stops'] if stop['students'] > 0 or stop['stop'] == 'BVRITH']
    
    if len(active_stops) < 2:
        print(f"⚠️  Route {route_data['bus_id']} has insufficient stops for visualization")
        return None
    
    fig, ax = plt.subplots(figsize=(18, 10))
    
    # London Underground inspired colors
    colors = ['#E32017', '#0019A8', '#FFD320', '#00A166', '#F386A1', 
              '#9B0058', '#000000', '#8F9155', '#FF6600', '#84B817']
    route_color = colors[route_index % len(colors)]
    
    # Calculate positions
    n_stops = len(active_stops)
    x_positions = np.linspace(2, 16, n_stops)
    
    # Create curved path
    y_base = 6
    y_positions = []
    for i in range(n_stops):
        curve = 1.5 * np.sin(i * np.pi / (n_stops - 1)) if n_stops > 1 else 0
        y_positions.append(y_base + curve)
    
    # Draw main route line
    ax.plot(x_positions, y_positions, color=route_color, linewidth=12, 
            solid_capstyle='round', alpha=0.9, zorder=2)
    
    # Draw stops
    for i, (stop, x, y) in enumerate(zip(active_stops, x_positions, y_positions)):
        # Stop circle
        if stop['stop'] == 'BVRITH':
            # College campus - special styling
            circle = plt.Circle((x, y), 0.5, color='white', ec='red', linewidth=4, zorder=4)
            ax.add_patch(circle)
            ax.text(x, y, 'COLLEGE', ha='center', va='center', fontsize=8, fontweight='bold', zorder=5)
        else:
            circle = plt.Circle((x, y), 0.3, color='white', ec=route_color, linewidth=3, zorder=4)
            ax.add_patch(circle)
        
        # Stop name
        stop_name = stop['stop'].replace('_', ' ').replace('X ROAD', 'X-RD')
        if len(stop_name) > 15:
            stop_name = stop_name[:12] + "..."
        
        # Alternate text position
        text_y = y - 1.2 if i % 2 == 0 else y + 1.2
        text_va = 'top' if i % 2 == 0 else 'bottom'
        
        ax.text(x, text_y, stop_name, ha='center', va=text_va, 
               fontsize=9, fontweight='bold', rotation=0,
               bbox=dict(boxstyle="round,pad=0.2", facecolor='white', alpha=0.9, edgecolor=route_color))
        
        # Student count badge
        if stop['students'] > 0:
            badge_y = y + 0.7 if i % 2 == 0 else y - 0.7
            badge = plt.Circle((x, badge_y), 0.25, color='#FF4444', zorder=5)
            ax.add_patch(badge)
            ax.text(x, badge_y, str(stop['students']), ha='center', va='center', 
                   fontsize=9, fontweight='bold', color='white', zorder=6)
    
    # Route information panel
    route_time = calculate_route_time(route_data['stops'], matrix_data)
    capacity = route_data.get('bus_capacity', 50)
    utilization = (route_data['students_served'] / capacity) * 100
    
    info_text = f"Route: {route_data['bus_id']}\n"
    info_text += f"Students: {route_data['students_served']}/{capacity} ({utilization:.0f}%)\n"
    info_text += f"Time: {route_time:.0f} minutes\n"
    info_text += f"Active Stops: {len([s for s in active_stops if s['students'] > 0])}"
    
    # Info box
    ax.text(1, 9, info_text, ha='left', va='top', fontsize=11, fontweight='bold',
           bbox=dict(boxstyle="round,pad=0.5", facecolor=route_color, alpha=0.15, edgecolor=route_color))
    
    # Legend
    ax.text(1, 2.5, "● College Campus", fontsize=10, va='center', color='red', fontweight='bold')
    ax.text(5, 2.5, "● Bus Stop", fontsize=10, va='center', color=route_color, fontweight='bold')
    ax.text(9, 2.5, "● Student Count", fontsize=10, va='center', color='#FF4444', fontweight='bold')
    
    # Title
    ax.set_title(f"{title_prefix}TUBE MAP: {route_data['bus_id']}", 
                fontsize=18, fontweight='bold', pad=20)
    
    # Styling
    ax.set_xlim(0, 18)
    ax.set_ylim(1, 11)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.grid(True, alpha=0.1)
    
    plt.tight_layout()
    return fig

def demo_route_analysis(route_index, optimized_data, original_data, matrix_data, student_df):
    """Demonstrate detailed route analysis"""
    route = optimized_data['routes'][route_index]
    
    print(f"\n🚌 DETAILED ROUTE ANALYSIS: {route['bus_id']}")
    print("=" * 60)
    
    # Create tube map
    fig = create_tube_map_demo(route, route_index, matrix_data, "OPTIMIZED ")
    if fig:
        filename = f"demo_tube_map_{route['bus_id']}.png"
        fig.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"💾 Tube map saved as: {filename}")
        plt.close(fig)  # Close to save memory
    
    # Time comparison
    optimized_time = calculate_route_time(route['stops'], matrix_data)
    original_time = 0
    if route_index < len(original_data['routes']):
        original_time = calculate_route_time(original_data['routes'][route_index]['stops'], matrix_data)
    
    time_saved = original_time - optimized_time
    
    print(f"\n⏱️  TIME COMPARISON:")
    print(f"   Before Optimization: {original_time:.0f} minutes")
    print(f"   After Optimization:  {optimized_time:.0f} minutes")
    print(f"   Time Saved:          {time_saved:.0f} minutes")
    if original_time > 0:
        print(f"   Efficiency Gain:     {(time_saved/original_time*100):.1f}%")
    
    # Route details
    active_stops = [stop for stop in route['stops'] if stop['students'] > 0]
    print(f"\n🛑 ROUTE DETAILS:")
    print(f"   Total Students: {route['students_served']}")
    print(f"   Bus Capacity: {route.get('bus_capacity', 50)}")
    print(f"   Active Stops: {len(active_stops)}")
    print(f"   Route Path: BVRITH → {' → '.join([stop['stop'] for stop in active_stops])}")
    
    return {
        'route_id': route['bus_id'],
        'students': route['students_served'],
        'original_time': original_time,
        'optimized_time': optimized_time,
        'time_saved': time_saved,
        'efficiency_gain': (time_saved/original_time*100) if original_time > 0 else 0
    }

def generate_comprehensive_report(optimized_data, original_data, matrix_data):
    """Generate comprehensive optimization report"""
    print(f"\n📊 COMPREHENSIVE OPTIMIZATION REPORT")
    print("=" * 80)
    
    current_time = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
    print(f"📅 Generated on: {current_time}")
    print("=" * 80)
    
    # Overall statistics
    total_optimized = sum(calculate_route_time(route['stops'], matrix_data) for route in optimized_data['routes'])
    total_original = sum(calculate_route_time(route['stops'], matrix_data) for route in original_data['routes'])
    total_saved = total_original - total_optimized
    
    print(f"\n🎯 OVERALL PERFORMANCE:")
    print(f"   Total Routes: {len(optimized_data['routes'])}")
    print(f"   Total Students: {optimized_data['summary']['total_students_served']}")
    print(f"   Original Total Time: {total_original:.0f} minutes ({total_original/60:.1f} hours)")
    print(f"   Optimized Total Time: {total_optimized:.0f} minutes ({total_optimized/60:.1f} hours)")
    print(f"   Total Time Saved: {total_saved:.0f} minutes ({total_saved/60:.1f} hours)")
    print(f"   Overall Efficiency: {(total_saved/total_original*100):.1f}% improvement")
    
    # Route-by-route analysis
    print(f"\n📋 ROUTE-BY-ROUTE PERFORMANCE:")
    print("-" * 80)
    print(f"{'Route':<12} {'Students':<10} {'Before':<10} {'After':<10} {'Saved':<10} {'Gain %':<10}")
    print("-" * 80)
    
    improvements = []
    for i, route in enumerate(optimized_data['routes']):
        optimized_time = calculate_route_time(route['stops'], matrix_data)
        original_time = 0
        if i < len(original_data['routes']):
            original_time = calculate_route_time(original_data['routes'][i]['stops'], matrix_data)
        
        time_saved = original_time - optimized_time
        efficiency = (time_saved / original_time * 100) if original_time > 0 else 0
        
        print(f"{route['bus_id']:<12} {route['students_served']:<10} {original_time:<10.0f} {optimized_time:<10.0f} {time_saved:<10.0f} {efficiency:<10.1f}")
        
        improvements.append({
            'route': route['bus_id'],
            'efficiency': efficiency,
            'time_saved': time_saved
        })
    
    # Best and worst performers
    improvements.sort(key=lambda x: x['efficiency'], reverse=True)
    
    print(f"\n🏆 TOP PERFORMERS:")
    for i, route in enumerate(improvements[:3]):
        print(f"   {i+1}. {route['route']}: {route['efficiency']:.1f}% improvement ({route['time_saved']:.0f} min saved)")
    
    print(f"\n⚠️  ROUTES NEEDING ATTENTION:")
    for route in improvements[-3:]:
        if route['efficiency'] < 0:
            print(f"   • {route['route']}: {abs(route['efficiency']):.1f}% increase ({abs(route['time_saved']):.0f} min added)")
    
    return improvements

def main():
    """Main demonstration function"""
    print("🚌 ENHANCED BUS ROUTE VISUALIZATION SYSTEM")
    print("=" * 60)
    print("This demo showcases the complete visualization and analysis system")
    print("=" * 60)
    
    try:
        # Load data
        optimized_data, original_data, matrix_data, student_df = load_data()
        
        # Demo route analysis for first 3 routes
        print(f"\n🎯 DEMONSTRATING ROUTE ANALYSIS (First 3 Routes)")
        print("=" * 60)
        
        route_results = []
        for i in range(min(3, len(optimized_data['routes']))):
            result = demo_route_analysis(i, optimized_data, original_data, matrix_data, student_df)
            route_results.append(result)
            print()
        
        # Generate comprehensive report
        improvements = generate_comprehensive_report(optimized_data, original_data, matrix_data)
        
        # Save summary
        summary_data = {
            'timestamp': datetime.now().isoformat(),
            'total_routes': len(optimized_data['routes']),
            'total_students': optimized_data['summary']['total_students_served'],
            'demo_routes': route_results,
            'all_improvements': improvements
        }
        
        with open('demo_visualization_summary.json', 'w') as f:
            json.dump(summary_data, f, indent=2)
        
        print(f"\n✅ DEMO COMPLETE!")
        print("=" * 60)
        print(f"📄 Files generated:")
        print(f"   • Tube maps: demo_tube_map_Route_*.png")
        print(f"   • Summary: demo_visualization_summary.json")
        print(f"   • Comparison report: detailed_optimization_comparison.csv")
        
        print(f"\n🎯 NEXT STEPS:")
        print(f"   • Run 'uv run python enhanced_route_visualizer.py' for interactive mode")
        print(f"   • Run 'uv run python tube_map_generator.py' for individual tube maps")
        print(f"   • Check generated PNG files for tube map visualizations")
        
    except FileNotFoundError as e:
        print(f"❌ Error: Required file not found - {e}")
        print("Please ensure all data files are present in the current directory.")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
