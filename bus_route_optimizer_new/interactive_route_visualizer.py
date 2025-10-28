#!/usr/bin/env python3
import json
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import numpy as np
from datetime import datetime
import os

class RouteVisualizer:
    def __init__(self):
        self.load_data()
        self.colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', 
                      '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9',
                      '#F8C471', '#82E0AA', '#F1948A', '#85C1E9', '#D7BDE2']
    
    def load_data(self):
        """Load all required data files"""
        with open('optimization_results.json', 'r') as f:
            self.optimized_data = json.load(f)
        
        with open('optimization_results.json.backup', 'r') as f:
            self.original_data = json.load(f)
        
        with open('travel_matrix.json', 'r') as f:
            self.matrix_data = json.load(f)
        
        self.student_df = pd.read_csv('student_data.csv')
    
    def calculate_route_time(self, stops):
        """Calculate total time for a route"""
        locations = self.matrix_data['locations']
        distance_matrix = self.matrix_data['distance_matrix']
        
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
    
    def get_students_for_stop(self, route_num, stop_name):
        """Get students boarding at a specific stop"""
        stop_key = stop_name.upper().replace("'", "").replace('"', '')
        route_students = self.student_df[self.student_df['route'] == route_num]
        
        exact_match = route_students[route_students['halt'].str.upper() == stop_key]
        if not exact_match.empty:
            return exact_match[['name', 'roll_no']].to_dict('records')
        
        first_word = stop_key.split()[0] if stop_key.split() else stop_key
        partial_match = route_students[
            route_students['halt'].str.upper().str.contains(first_word, case=False, na=False, regex=False)
        ]
        
        return partial_match[['name', 'roll_no']].to_dict('records')
    
    def create_tube_map(self, route_data, route_index, is_optimized=True):
        """Create a tube map style visualization for a single route"""
        fig, ax = plt.subplots(figsize=(16, 10))
        
        stops = route_data['stops']
        active_stops = [stop for stop in stops if stop['students'] > 0 or stop['stop'] == 'BVRITH']
        
        # Calculate positions
        n_stops = len(active_stops)
        if n_stops <= 1:
            return fig
        
        # Create curved path
        x_positions = np.linspace(1, 15, n_stops)
        y_positions = 5 + 2 * np.sin(np.linspace(0, np.pi, n_stops))
        
        # Draw route line
        ax.plot(x_positions, y_positions, color=self.colors[route_index % len(self.colors)], 
                linewidth=8, alpha=0.7, zorder=1)
        
        # Draw stops
        for i, (stop, x, y) in enumerate(zip(active_stops, x_positions, y_positions)):
            # Stop circle
            circle_color = '#FF4444' if stop['stop'] == 'BVRITH' else self.colors[route_index % len(self.colors)]
            circle = plt.Circle((x, y), 0.3, color=circle_color, zorder=3)
            ax.add_patch(circle)
            
            # Stop name
            stop_name = stop['stop'].replace('_', ' ')
            ax.text(x, y-0.8, stop_name, ha='center', va='top', fontsize=10, 
                   fontweight='bold', rotation=45 if len(stop_name) > 10 else 0)
            
            # Student count
            if stop['students'] > 0:
                ax.text(x, y+0.5, f"{stop['students']} 👥", ha='center', va='bottom', 
                       fontsize=12, fontweight='bold', color='darkblue')
        
        # Route info box
        route_time = self.calculate_route_time(stops)
        info_text = f"🚌 {route_data['bus_id']}\n"
        info_text += f"👥 Students: {route_data['students_served']}\n"
        info_text += f"⏱️ Time: {route_time:.0f} min\n"
        info_text += f"🎯 Capacity: {route_data['students_served']}/{route_data.get('bus_capacity', 50)}"
        
        bbox = FancyBboxPatch((0.5, 7), 4, 2, boxstyle="round,pad=0.1", 
                             facecolor='lightblue', alpha=0.8, zorder=2)
        ax.add_patch(bbox)
        ax.text(2.5, 8, info_text, ha='center', va='center', fontsize=11, fontweight='bold')
        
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
    
    def show_route_selection_menu(self):
        """Display route selection menu"""
        print("\n🚌 INTERACTIVE ROUTE VISUALIZER")
        print("=" * 60)
        print("📋 Available Routes:")
        
        for i, route in enumerate(self.optimized_data['routes'], 1):
            students = route['students_served']
            time = self.calculate_route_time(route['stops'])
            print(f"   {i:2d}. {route['bus_id']} - {students} students, {time:.0f} min")
        
        print(f"   {len(self.optimized_data['routes'])+1:2d}. Show All Routes Overview")
        print(f"   {len(self.optimized_data['routes'])+2:2d}. Generate Comparison Report")
        print("    0. Exit")
        
        while True:
            try:
                choice = int(input("\n🎯 Select route number: "))
                if choice == 0:
                    return None
                elif choice <= len(self.optimized_data['routes']):
                    return choice - 1
                elif choice == len(self.optimized_data['routes']) + 1:
                    return 'overview'
                elif choice == len(self.optimized_data['routes']) + 2:
                    return 'report'
                else:
                    print("❌ Invalid choice. Please try again.")
            except ValueError:
                print("❌ Please enter a valid number.")
    
    def show_route_details(self, route_index):
        """Show detailed route information and visualization"""
        route = self.optimized_data['routes'][route_index]
        
        # Create tube map
        fig = self.create_tube_map(route, route_index, True)
        plt.show()
        
        # Show detailed information
        print(f"\n📊 DETAILED ROUTE ANALYSIS - {route['bus_id']}")
        print("=" * 60)
        
        # Calculate times
        optimized_time = self.calculate_route_time(route['stops'])
        original_time = 0
        if route_index < len(self.original_data['routes']):
            original_time = self.calculate_route_time(self.original_data['routes'][route_index]['stops'])
        
        time_saved = original_time - optimized_time
        
        print(f"⏱️  Time Comparison:")
        print(f"   Before Optimization: {original_time:.0f} minutes")
        print(f"   After Optimization:  {optimized_time:.0f} minutes")
        print(f"   Time Saved:          {time_saved:.0f} minutes ({(time_saved/original_time*100):.1f}% reduction)")
        
        print(f"\n👥 Student Details:")
        active_stops = [stop for stop in route['stops'] if stop['students'] > 0]
        
        for stop in active_stops:
            students_list = self.get_students_for_stop(route_index + 1, stop['stop'])
            print(f"\n📍 {stop['stop']} ({stop['students']} students):")
            for student in students_list:
                print(f"   • {student['name']} ({student['roll_no']})")
        
        input("\n📱 Press Enter to continue...")
    
    def show_overview(self):
        """Show overview of all routes"""
        fig, axes = plt.subplots(3, 5, figsize=(25, 15))
        axes = axes.flatten()
        
        for i, route in enumerate(self.optimized_data['routes']):
            if i < len(axes):
                ax = axes[i]
                
                # Mini tube map
                stops = [stop for stop in route['stops'] if stop['students'] > 0 or stop['stop'] == 'BVRITH']
                n_stops = len(stops)
                
                if n_stops > 1:
                    x_pos = np.linspace(0, 10, n_stops)
                    y_pos = 5 + np.sin(np.linspace(0, np.pi, n_stops))
                    
                    ax.plot(x_pos, y_pos, color=self.colors[i % len(self.colors)], linewidth=4)
                    
                    for j, (stop, x, y) in enumerate(zip(stops, x_pos, y_pos)):
                        color = '#FF4444' if stop['stop'] == 'BVRITH' else self.colors[i % len(self.colors)]
                        ax.scatter(x, y, s=100, color=color, zorder=3)
                        if stop['students'] > 0:
                            ax.text(x, y+0.5, str(stop['students']), ha='center', fontsize=8, fontweight='bold')
                
                ax.set_title(f"{route['bus_id']}\n{route['students_served']} students", fontsize=10, fontweight='bold')
                ax.set_xlim(-1, 11)
                ax.set_ylim(3, 8)
                ax.axis('off')
        
        # Hide unused subplots
        for i in range(len(self.optimized_data['routes']), len(axes)):
            axes[i].axis('off')
        
        plt.suptitle("🚌 ALL ROUTES OVERVIEW", fontsize=20, fontweight='bold')
        plt.tight_layout()
        plt.show()
        
        input("\n📱 Press Enter to continue...")
    
    def generate_comparison_report(self):
        """Generate detailed comparison report"""
        print("\n📊 OPTIMIZATION COMPARISON REPORT")
        print("=" * 80)
        
        current_time = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
        print(f"📅 Generated on: {current_time}")
        print("=" * 80)
        
        # Calculate totals
        optimized_total = sum(self.calculate_route_time(route['stops']) for route in self.optimized_data['routes'])
        original_total = sum(self.calculate_route_time(route['stops']) for route in self.original_data['routes'])
        total_saved = original_total - optimized_total
        
        print(f"\n🎯 OVERALL SUMMARY:")
        print(f"   Total Routes: {len(self.optimized_data['routes'])}")
        print(f"   Total Students: {self.optimized_data['summary']['total_students_served']}")
        print(f"   Original Total Time: {original_total:.0f} minutes")
        print(f"   Optimized Total Time: {optimized_total:.0f} minutes")
        print(f"   Total Time Saved: {total_saved:.0f} minutes ({(total_saved/original_total*100):.1f}% reduction)")
        
        print(f"\n📋 ROUTE-BY-ROUTE COMPARISON:")
        print("-" * 80)
        print(f"{'Route':<12} {'Students':<10} {'Before':<10} {'After':<10} {'Saved':<10} {'% Saved':<10}")
        print("-" * 80)
        
        report_data = []
        for i, route in enumerate(self.optimized_data['routes']):
            optimized_time = self.calculate_route_time(route['stops'])
            original_time = 0
            if i < len(self.original_data['routes']):
                original_time = self.calculate_route_time(self.original_data['routes'][i]['stops'])
            
            time_saved = original_time - optimized_time
            percent_saved = (time_saved / original_time * 100) if original_time > 0 else 0
            
            print(f"{route['bus_id']:<12} {route['students_served']:<10} {original_time:<10.0f} {optimized_time:<10.0f} {time_saved:<10.0f} {percent_saved:<10.1f}%")
            
            report_data.append({
                'Route': route['bus_id'],
                'Students': route['students_served'],
                'Original_Time': original_time,
                'Optimized_Time': optimized_time,
                'Time_Saved': time_saved,
                'Percent_Saved': percent_saved
            })
        
        # Save report to CSV
        df = pd.DataFrame(report_data)
        df.to_csv('optimization_comparison_report.csv', index=False)
        print(f"\n💾 Report saved to: optimization_comparison_report.csv")
        
        input("\n📱 Press Enter to continue...")
    
    def run(self):
        """Main interactive loop"""
        while True:
            choice = self.show_route_selection_menu()
            
            if choice is None:
                print("\n👋 Thank you for using the Route Visualizer!")
                break
            elif choice == 'overview':
                self.show_overview()
            elif choice == 'report':
                self.generate_comparison_report()
            else:
                self.show_route_details(choice)

if __name__ == "__main__":
    visualizer = RouteVisualizer()
    visualizer.run()
