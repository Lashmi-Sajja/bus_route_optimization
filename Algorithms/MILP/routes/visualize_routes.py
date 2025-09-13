#!/usr/bin/env python3
"""
Visualize evening drop-off routes
"""

import pandas as pd
import matplotlib.pyplot as plt
import json
import os

def create_route_visualization():
    """Create visualizations for the evening routes."""
    
    # Load student data
    students_df = pd.read_csv("data_foundation/student_data.csv")
    route_groups = students_df.groupby('route')
    
    # Prepare data for visualization
    route_data = []
    for route_id, group in route_groups:
        total_students = len(group)
        buses_needed = (total_students + 39) // 40
        stops_count = len(group['halt'].unique())
        
        route_data.append({
            'route': f'Route {route_id}',
            'students': total_students,
            'buses': buses_needed,
            'stops': stops_count
        })
    
    df = pd.DataFrame(route_data)
    
    # Create visualizations
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('Evening Bus Drop-off Routes Analysis', fontsize=16, fontweight='bold')
    
    # 1. Students per route
    bars1 = ax1.bar(df['route'], df['students'], color='skyblue', edgecolor='navy')
    ax1.set_title('Students per Route')
    ax1.set_ylabel('Number of Students')
    ax1.tick_params(axis='x', rotation=45)
    ax1.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for bar in bars1:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                f'{int(height)}', ha='center', va='bottom', fontsize=8)
    
    # 2. Buses needed per route
    colors = ['lightgreen' if x == 1 else 'orange' for x in df['buses']]
    bars2 = ax2.bar(df['route'], df['buses'], color=colors, edgecolor='darkgreen')
    ax2.set_title('Buses Needed per Route')
    ax2.set_ylabel('Number of Buses')
    ax2.tick_params(axis='x', rotation=45)
    ax2.set_ylim(0, 3)
    ax2.grid(axis='y', alpha=0.3)
    
    # Add value labels
    for bar in bars2:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + 0.05,
                f'{int(height)}', ha='center', va='bottom', fontsize=8)
    
    # 3. Stops per route
    bars3 = ax3.bar(df['route'], df['stops'], color='lightcoral', edgecolor='darkred')
    ax3.set_title('Number of Stops per Route')
    ax3.set_ylabel('Number of Stops')
    ax3.tick_params(axis='x', rotation=45)
    ax3.grid(axis='y', alpha=0.3)
    
    # Add value labels
    for bar in bars3:
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2., height + 0.2,
                f'{int(height)}', ha='center', va='bottom', fontsize=8)
    
    # 4. Summary pie chart - Bus distribution
    single_bus = len(df[df['buses'] == 1])
    double_bus = len(df[df['buses'] == 2])
    
    ax4.pie([single_bus, double_bus], 
            labels=[f'Single Bus\n({single_bus} routes)', f'Double Bus\n({double_bus} routes)'],
            colors=['lightgreen', 'orange'],
            autopct='%1.0f%%',
            startangle=90)
    ax4.set_title('Route Distribution by Bus Requirement')
    
    plt.tight_layout()
    
    # Save visualization
    os.makedirs("Algorithms/MILP/output", exist_ok=True)
    plt.savefig("Algorithms/MILP/output/routes_visualization.png", dpi=300, bbox_inches='tight')
    print("Visualization saved to: Algorithms/MILP/output/routes_visualization.png")
    
    # Create summary table
    print("\n" + "="*60)
    print("EVENING DROP-OFF ROUTES SUMMARY")
    print("="*60)
    print(f"{'Route':<8} {'Students':<10} {'Buses':<8} {'Stops':<8} {'Major Stop'}")
    print("-"*60)
    
    for route_id, group in route_groups:
        total_students = len(group)
        buses_needed = (total_students + 39) // 40
        stops_count = len(group['halt'].unique())
        major_stop = group['halt'].value_counts().index[0]
        
        print(f"Route {route_id:<2} {total_students:<10} {buses_needed:<8} {stops_count:<8} {major_stop[:25]}")
    
    print("-"*60)
    print(f"TOTAL:   {len(students_df):<10} {df['buses'].sum():<8} {df['stops'].sum():<8}")
    print("="*60)
    
    return df

def create_route_flow_diagram():
    """Create a simple text-based flow diagram."""
    
    students_df = pd.read_csv("data_foundation/student_data.csv")
    route_groups = students_df.groupby('route')
    
    print("\n" + "="*80)
    print("EVENING DROP-OFF ROUTE FLOW")
    print("="*80)
    
    for route_id, group in route_groups:
        stops_in_route = group['halt'].value_counts().sort_values(ascending=False)
        total_students = len(group)
        
        print(f"\nRoute {route_id}: {total_students} students")
        print("College Campus → ", end="")
        
        # Show top 3 stops
        top_stops = stops_in_route.head(3)
        for i, (stop, count) in enumerate(top_stops.items()):
            if i > 0:
                print(" → ", end="")
            print(f"{stop}({count})", end="")
        
        if len(stops_in_route) > 3:
            print(f" → ... +{len(stops_in_route)-3} more stops")
        else:
            print()

if __name__ == "__main__":
    df = create_route_visualization()
    create_route_flow_diagram()
