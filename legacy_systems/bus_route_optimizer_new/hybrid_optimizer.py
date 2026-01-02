#!/usr/bin/env python3
"""
Hybrid Bus Route Optimizer
Combines VRP solver with geographic optimization and route correction
"""

import json
import pandas as pd
import sys
from pathlib import Path

# Import existing components
sys.path.append(str(Path(__file__).parent))
from src.bus_optimizer.vrp_solver import VRPSolver
from src.bus_optimizer.data_loader import load_data
from optimized_data_loader import load_travel_matrix_data
from fast_vrp_solver import FastVRPSolver

def load_existing_assignments():
    """Load existing student route assignments"""
    try:
        df = pd.read_csv('student_data.csv')
        print(f"   ✅ Loaded {len(df)} student assignments")
        
        # Group by route
        route_assignments = {}
        for _, row in df.iterrows():
            route_num = row['route']
            halt = row['halt']
            if route_num not in route_assignments:
                route_assignments[route_num] = []
            route_assignments[route_num].append(halt)
        
        return route_assignments
    except Exception as e:
        print(f"   ⚠️  Could not load existing assignments: {e}")
        return {}

def calculate_geographic_distances():
    """Calculate distances from BVRITH for geographic optimization"""
    try:
        coords_df = pd.read_csv('locations_with_coords.csv')
        bvrith_lat, bvrith_lon = 17.54865, 78.3856
        
        distances = {}
        for _, row in coords_df.iterrows():
            location = row['location']
            lat, lon = row['latitude'], row['longitude']
            
            # Simple distance calculation
            dist = ((lat - bvrith_lat)**2 + (lon - bvrith_lon)**2)**0.5
            distances[location] = dist
        
        return distances
    except Exception as e:
        print(f"   ⚠️  Could not calculate distances: {e}")
        return {}

def hybrid_optimize():
    """Main hybrid optimization function"""
    print("🚀 Hybrid Bus Route Optimization")
    print("=" * 50)
    
    # Step 1: Try VRP Solver (Primary)
    print("\n🔧 Step 1: VRP Optimization")
    try:
        # Use fast VRP solver with travel matrix
        travel_data = load_travel_matrix_data()
        solver = FastVRPSolver(travel_data)
        vrp_solution = solver.solve()
        
        if vrp_solution:
            print("   ✅ VRP optimization successful")
            primary_solution = vrp_solution
            optimization_method = "VRP_Solver"
        else:
            raise Exception("VRP solver returned no solution")
            
    except Exception as e:
        print(f"   ❌ VRP optimization failed: {e}")
        primary_solution = None
        optimization_method = None
    
    # Step 2: Geographic Optimization (Fallback/Enhancement)
    print("\n📍 Step 2: Geographic Optimization")
    existing_assignments = load_existing_assignments()
    geographic_distances = calculate_geographic_distances()
    
    if existing_assignments and geographic_distances:
        print("   ✅ Geographic data available")
        
        # If VRP failed, use geographic as primary
        if not primary_solution:
            print("   🔄 Using geographic optimization as primary method")
            # Load existing optimized routes
            try:
                with open('optimized_existing_routes.json', 'r') as f:
                    primary_solution = json.load(f)
                optimization_method = "Geographic_Distance"
            except:
                print("   ❌ Could not load geographic solution")
                return None
    
    # Step 3: Route Correction and Enhancement
    print("\n🔧 Step 3: Route Correction")
    if primary_solution:
        # Apply corrections based on geographic logic
        corrected_solution = apply_geographic_corrections(primary_solution, geographic_distances)
        
        # Add optimization metadata
        corrected_solution['optimization_info'] = {
            'primary_method': optimization_method,
            'geographic_correction': True,
            'hybrid_approach': True
        }
        
        return corrected_solution
    
    return None

def apply_geographic_corrections(solution, distances):
    """Apply geographic corrections to optimize route sequences"""
    print("   🗺️  Applying geographic corrections...")
    
    corrected_routes = []
    
    for route in solution['routes']:
        stops = route['stops']
        
        # Sort stops by distance from BVRITH (except depot)
        depot_stops = [s for s in stops if s['students'] == 0]  # Depot/endpoints
        student_stops = [s for s in stops if s['students'] > 0]  # Actual stops
        
        # Sort student stops by geographic distance
        if distances:
            student_stops.sort(key=lambda x: distances.get(x['stop'], float('inf')))
        
        # Reconstruct route: depot -> sorted stops -> endpoint
        corrected_stops = []
        if depot_stops:
            corrected_stops.append(depot_stops[0])  # Start depot
        corrected_stops.extend(student_stops)
        if len(depot_stops) > 1:
            corrected_stops.append(depot_stops[-1])  # End depot
        
        # Update route
        corrected_route = route.copy()
        corrected_route['stops'] = corrected_stops
        corrected_route['optimization'] = 'hybrid_vrp_geographic'
        corrected_routes.append(corrected_route)
    
    # Update solution
    corrected_solution = solution.copy()
    corrected_solution['routes'] = corrected_routes
    
    return corrected_solution

def save_hybrid_results(solution):
    """Save hybrid optimization results"""
    output_file = 'hybrid_optimization_results.json'
    
    with open(output_file, 'w') as f:
        json.dump(solution, f, indent=2)
    
    print(f"   💾 Results saved to: {output_file}")
    return output_file

def main():
    """Main execution function"""
    solution = hybrid_optimize()
    
    if solution:
        print("\n✅ Hybrid Optimization Complete!")
        
        # Save results
        output_file = save_hybrid_results(solution)
        
        # Display summary
        summary = solution.get('summary', {})
        opt_info = solution.get('optimization_info', {})
        
        print(f"\n📊 Solution Summary:")
        print(f"   Method: {opt_info.get('primary_method', 'Unknown')}")
        print(f"   Buses: {summary.get('total_buses_used', 'N/A')}")
        print(f"   Students: {summary.get('total_students_served', 'N/A')}")
        print(f"   Geographic correction: {opt_info.get('geographic_correction', False)}")
        
        print(f"\n🎯 Next Steps:")
        print(f"   View results: python display_hybrid_results.py")
        
        return True
    else:
        print("\n❌ Hybrid optimization failed!")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
