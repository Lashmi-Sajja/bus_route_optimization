#!/usr/bin/env python3
"""
Test script to run both Clark-Wright and OR-Tools algorithms
and compare their performance on bus routing optimization.
"""

import pandas as pd
import json
import sys
import os
from pathlib import Path

def load_student_data():
    """Load and process student data from CSV."""
    try:
        df = pd.read_csv('data_foundation/student_data.csv')
        print(f"Loaded {len(df)} student records")
        
        # Group by halt (bus stop) to get demand
        demand_by_stop = df.groupby('halt').size().to_dict()
        print(f"Found {len(demand_by_stop)} unique bus stops")
        
        return demand_by_stop
    except Exception as e:
        print(f"Error loading student data: {e}")
        return {}

def load_locations():
    """Load location data with coordinates."""
    try:
        df = pd.read_csv('data_foundation/locations_with_coords.csv')
        print(f"Loaded {len(df)} locations")
        return df.to_dict('records')
    except Exception as e:
        print(f"Error loading locations: {e}")
        return []

def create_distance_matrix(locations):
    """Create a simple distance matrix based on coordinates."""
    import math
    
    n = len(locations)
    matrix = [[0] * n for _ in range(n)]
    
    for i in range(n):
        for j in range(n):
            if i != j:
                lat1, lon1 = locations[i]['latitude'], locations[i]['longitude']
                lat2, lon2 = locations[j]['latitude'], locations[j]['longitude']
                
                # Simple Euclidean distance (not accurate for real geo distances)
                distance = math.sqrt((lat2 - lat1)**2 + (lon2 - lon1)**2) * 100
                matrix[i][j] = int(distance)
    
    return matrix

def test_clark_wright():
    """Test Clark-Wright algorithm implementation."""
    print("\n=== TESTING CLARK-WRIGHT ALGORITHM ===")
    
    try:
        # Check if data files exist
        stops_file = Path('Algorithms/Clark_wright_algorithm/data/bus_stops_combined.xlsx')
        times_file = Path('Algorithms/Clark_wright_algorithm/data/travel_times_combined.xlsx')
        
        if not stops_file.exists():
            print(f"❌ Missing file: {stops_file}")
            return False
            
        if not times_file.exists():
            print(f"❌ Missing file: {times_file}")
            return False
            
        print("✅ Data files found")
        
        # Try to import and run
        sys.path.append('Algorithms/Clark_wright_algorithm/src')
        from clarke_wright_solver import load_data, clarke_wright
        
        bus_stops, travel_times = load_data(str(stops_file), str(times_file))
        print(f"✅ Loaded {len(bus_stops)} stops and {travel_times.shape} travel times matrix")
        
        # Find depot
        depot_rows = bus_stops[bus_stops['StopName'] == 'Depot']
        if depot_rows.empty:
            print("❌ No depot found in data")
            return False
            
        depot_id = depot_rows['StopID'].iloc[0]
        print(f"✅ Found depot with ID: {depot_id}")
        
        # Run algorithm with smaller capacity to test
        routes = clarke_wright(bus_stops, travel_times, bus_capacity=30, depot_id=depot_id)
        print(f"✅ Generated {len(routes)} routes")
        
        return True
        
    except Exception as e:
        print(f"❌ Clark-Wright test failed: {e}")
        return False

def test_or_tools():
    """Test OR-Tools implementation."""
    print("\n=== TESTING OR-TOOLS IMPLEMENTATION ===")
    
    try:
        from ortools.constraint_solver import routing_enums_pb2
        from ortools.constraint_solver import pywrapcp
        
        # Load our data
        student_data = load_student_data()
        locations = load_locations()
        
        if not student_data or not locations:
            print("❌ Failed to load required data")
            return False
            
        # Create simple test data
        num_locations = min(10, len(locations))  # Limit for testing
        test_locations = locations[:num_locations]
        
        # Create distance matrix
        distance_matrix = create_distance_matrix(test_locations)
        
        # Create demands (simplified)
        demands = [0]  # Depot has 0 demand
        for i in range(1, num_locations):
            location_name = test_locations[i]['name']
            demand = student_data.get(location_name, 1)  # Default 1 if not found
            demands.append(demand)
        
        print(f"✅ Created test data: {num_locations} locations, demands: {demands}")
        
        # Create routing model
        manager = pywrapcp.RoutingIndexManager(
            len(distance_matrix),  # Number of locations
            2,  # Number of vehicles
            0   # Depot index
        )
        
        routing = pywrapcp.RoutingModel(manager)
        
        # Distance callback
        def distance_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return distance_matrix[from_node][to_node]
        
        transit_callback_index = routing.RegisterTransitCallback(distance_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Add capacity constraint
        def demand_callback(from_index):
            from_node = manager.IndexToNode(from_index)
            return demands[from_node]
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            [30, 30],  # vehicle maximum capacities
            True,  # start cumul to zero
            'Capacity'
        )
        
        # Solve
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.time_limit.seconds = 30
        
        print("🔄 Solving with OR-Tools...")
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            print("✅ OR-Tools found a solution!")
            
            # Print solution
            total_distance = 0
            for vehicle_id in range(2):
                index = routing.Start(vehicle_id)
                route_distance = 0
                route_load = 0
                route_nodes = []
                
                while not routing.IsEnd(index):
                    node_index = manager.IndexToNode(index)
                    route_nodes.append(node_index)
                    route_load += demands[node_index]
                    previous_index = index
                    index = solution.Value(routing.NextVar(index))
                    route_distance += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
                
                route_nodes.append(manager.IndexToNode(index))  # Add final depot
                
                if len(route_nodes) > 2:  # More than just depot->depot
                    print(f"  Vehicle {vehicle_id}: {route_nodes}, Load: {route_load}, Distance: {route_distance}")
                    total_distance += route_distance
            
            print(f"  Total distance: {total_distance}")
            return True
        else:
            print("❌ OR-Tools could not find a solution")
            return False
            
    except Exception as e:
        print(f"❌ OR-Tools test failed: {e}")
        return False

def main():
    """Run all tests and report issues."""
    print("🚌 BUS ROUTING OPTIMIZATION TEST SUITE")
    print("=" * 50)
    
    # Test Clark-Wright
    cw_success = test_clark_wright()
    
    # Test OR-Tools
    ot_success = test_or_tools()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS SUMMARY")
    print(f"Clark-Wright Algorithm: {'✅ PASS' if cw_success else '❌ FAIL'}")
    print(f"OR-Tools Implementation: {'✅ PASS' if ot_success else '❌ FAIL'}")
    
    if not cw_success or not ot_success:
        print("\n🔧 ISSUES IDENTIFIED:")
        if not cw_success:
            print("- Clark-Wright algorithm has data or implementation issues")
        if not ot_success:
            print("- OR-Tools implementation needs debugging")
    else:
        print("\n🎉 All tests passed! Both algorithms are working.")

if __name__ == "__main__":
    main()
