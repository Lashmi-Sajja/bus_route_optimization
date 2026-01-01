#!/usr/bin/env python3

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / "src"))

from data_processor import DataProcessor
from route_optimizer import RouteOptimizer

def test_route_optimizer():
    """Test the route optimization engine"""
    print("Testing Route Optimization Engine...")
    print("=" * 50)
    
    # Step 1: Get optimization data
    print("1. Loading optimization data...")
    processor = DataProcessor()
    opt_data = processor.create_optimization_data()
    print(f"   ✅ Data loaded: {len(opt_data['all_stops'])} stops, {opt_data['num_buses']} buses")
    
    # Step 2: Initialize optimizer
    print("\n2. Initializing route optimizer...")
    optimizer = RouteOptimizer(opt_data)
    print(f"   ✅ Optimizer ready")
    print(f"   - Distance matrix: {optimizer.distance_matrix.shape}")
    print(f"   - Total demand: {sum(optimizer.demands)}")
    print(f"   - Fleet capacity: {sum(optimizer.bus_capacities)}")
    
    # Step 3: Run optimization
    print("\n3. Running CVRP optimization...")
    solution = optimizer.optimize_routes()
    
    if solution:
        print("\n4. Solution Analysis:")
        active_routes = [r for r in solution['routes'].values() if len(r['stops']) > 2]
        print(f"   - Active routes: {len(active_routes)}")
        print(f"   - Total objective: {solution['objective']}")
        
        print("\n   Route Summary:")
        for route_id, route in solution['routes'].items():
            if len(route['stops']) > 2:  # Has actual stops beyond depot
                print(f"   Route {route_id+1}: {len(route['stops'])-1} stops, "
                      f"{route['load']} students, distance: {route['distance']}")
    
    print("\nRoute Optimization Test Complete! ✅")

if __name__ == "__main__":
    test_route_optimizer()
