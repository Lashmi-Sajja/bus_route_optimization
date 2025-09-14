import matplotlib.pyplot as plt
import numpy as np
from typing import List
from ..models.models import Solution, Stop


class RouteVisualizer:
    def __init__(self):
        self.colors = plt.cm.tab20(np.linspace(0, 1, 20))
    
    def plot_individual_routes(self, solution: Solution, stops: List[Stop], save_dir: str, depot_location: tuple):
        """Create individual route graphs for each bus"""
        import os
        os.makedirs(save_dir, exist_ok=True)
        
        depot_lat, depot_lon = depot_location
        
        for route in solution.routes:
            if not route.stops:
                continue
                
            plt.figure(figsize=(10, 8))
            
            # Plot route path
            route_lons = [depot_lon] + [stop.longitude for stop in route.stops] + [depot_lon]
            route_lats = [depot_lat] + [stop.latitude for stop in route.stops] + [depot_lat]
            
            # Plot route line
            plt.plot(route_lons, route_lats, 'b-', linewidth=3, alpha=0.7, label='Route Path')
            
            # Plot depot
            plt.scatter(depot_lon, depot_lat, c='red', s=200, marker='s', label='Depot', zorder=5)
            
            # Plot stops with numbers
            for i, stop in enumerate(route.stops):
                plt.scatter(stop.longitude, stop.latitude, c='blue', s=100, zorder=4)
                plt.annotate(f'{i+1}', (stop.longitude, stop.latitude), 
                           xytext=(5, 5), textcoords='offset points', fontsize=8, 
                           bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
            
            plt.title(f'Bus {route.bus_id} Route\n{len(route.stops)} stops, {route.total_demand} students, {route.total_distance:.1f} km')
            plt.xlabel('Longitude')
            plt.ylabel('Latitude')
            plt.legend()
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            # Save individual route
            route_file = f"{save_dir}/bus_{route.bus_id}_route.png"
            plt.savefig(route_file, dpi=150, bbox_inches='tight')
            plt.close()
        
        print(f"Individual route graphs saved to: {save_dir}/")

    def plot_routes(self, solution: Solution, stops: List[Stop], save_path: str = None, depot_location: tuple = None):
        """Create a simple route visualization"""
        plt.figure(figsize=(12, 8))
        
        # Use provided depot location or default
        if depot_location:
            depot_lat, depot_lon = depot_location
        else:
            depot_lat, depot_lon = 17.3850, 78.4867  # Fallback
        
        # Plot all stops as gray dots
        lats = [stop.latitude for stop in stops]
        lons = [stop.longitude for stop in stops]
        plt.scatter(lons, lats, c='lightgray', s=20, alpha=0.6, label='All Stops')
        
        # Plot depot
        plt.scatter(depot_lon, depot_lat, c='red', s=100, marker='s', label='Depot')
        
        # Plot each route with different colors
        for i, route in enumerate(solution.routes):
            if not route.stops:
                continue
                
            color = self.colors[i % len(self.colors)]
            
            # Get coordinates for this route
            route_lons = [depot_lon]  # Start from depot
            route_lats = [depot_lat]
            
            for stop in route.stops:
                route_lons.append(stop.longitude)
                route_lats.append(stop.latitude)
            
            route_lons.append(depot_lon)  # Return to depot
            route_lats.append(depot_lat)
            
            # Plot route line
            plt.plot(route_lons, route_lats, color=color, linewidth=2, alpha=0.7, 
                    label=f'Bus {route.bus_id} ({len(route.stops)} stops)')
            
            # Plot route stops
            plt.scatter(route_lons[1:-1], route_lats[1:-1], color=color, s=40, alpha=0.8)
        
        plt.xlabel('Longitude')
        plt.ylabel('Latitude')
        plt.title(f'Bus Routes Visualization\n{solution.total_buses_used} buses, {solution.total_distance:.1f} km total')
        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"Route visualization saved to: {save_path}")
        
        plt.show()
    
    def create_summary_table(self, solution: Solution):
        """Print a readable summary table"""
        print("\n" + "="*60)
        print(f"{'BUS ROUTES SUMMARY':^60}")
        print("="*60)
        print(f"{'Bus':<4} {'Stops':<6} {'Students':<9} {'Distance':<12} {'Efficiency':<10}")
        print("-"*60)
        
        for route in solution.routes:
            if route.stops:
                efficiency = route.total_demand / route.total_distance if route.total_distance > 0 else 0
                print(f"{route.bus_id:<4} {len(route.stops):<6} {route.total_demand:<9} "
                      f"{route.total_distance:<12.1f} {efficiency:<10.3f}")
        
        print("-"*60)
        print(f"{'TOTAL':<4} {sum(len(r.stops) for r in solution.routes):<6} "
              f"{sum(r.total_demand for r in solution.routes):<9} "
              f"{solution.total_distance:<12.1f}")
        print("="*60)
