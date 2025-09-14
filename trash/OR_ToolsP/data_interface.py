#!/usr/bin/env python3
"""
Data Integration Interface for OR-Tools VRP Solver
Connects Member 1's route_data.json with Member 2's time_matrix.json
"""

import json
import os
from vrp_solver import BusRouteOptimizer

class DataIntegrator:
    def __init__(self, data_dir="./data"):
        self.data_dir = data_dir
        self.route_data = None
        self.time_matrix = None
        
    def load_member1_data(self, filename="route_data.json"):
        """Load Member 1's extracted route and student data"""
        filepath = os.path.join(self.data_dir, filename)
        try:
            with open(filepath, 'r') as f:
                self.route_data = json.load(f)
            print(f"✓ Loaded route data from {filename}")
            return True
        except FileNotFoundError:
            print(f"⚠ Waiting for {filename} from Member 1...")
            return False
    
    def load_member2_data(self, filename="time_matrix.json"):
        """Load Member 2's time matrix data"""
        filepath = os.path.join(self.data_dir, filename)
        try:
            with open(filepath, 'r') as f:
                self.time_matrix = json.load(f)
            print(f"✓ Loaded time matrix from {filename}")
            return True
        except FileNotFoundError:
            print(f"⚠ Waiting for {filename} from Member 2...")
            return False
    
    def prepare_vrp_data(self):
        """Convert loaded data to OR-Tools VRP format"""
        if not self.route_data or not self.time_matrix:
            return None
            
        # Extract stop information
        stops = []
        demands = []
        stop_names = []
        
        # Add depot first (COLLEGE CAMPUS)
        stops.append("COLLEGE CAMPUS")
        demands.append(0)  # Depot has no student demand
        stop_names.append("COLLEGE CAMPUS")
        
        # Add route stops
        for route in ["route_1", "route_2"]:
            if route in self.route_data:
                for stop in self.route_data[route]["stops"]:
                    stops.append(stop["stop_name"])
                    demands.append(stop["student_count"])
                    stop_names.append(stop["stop_name"])
        
        # Get time matrix (assuming it matches stop order)
        time_matrix = self.time_matrix.get("matrix", [])
        
        return {
            "time_matrix": time_matrix,
            "demands": demands,
            "stop_names": stop_names,
            "stops": stops
        }
    
    def run_optimization(self):
        """Run complete optimization pipeline"""
        print("Starting Bus Route Optimization...")
        
        # Load data
        data1_ready = self.load_member1_data()
        data2_ready = self.load_member2_data()
        
        if not (data1_ready and data2_ready):
            print("Cannot proceed - missing data files")
            return None
        
        # Prepare VRP data
        vrp_data = self.prepare_vrp_data()
        if not vrp_data:
            print("Failed to prepare VRP data")
            return None
        
        # Run optimization
        optimizer = BusRouteOptimizer()
        solution = optimizer.solve_vrp(
            vrp_data["time_matrix"],
            vrp_data["demands"],
            vrp_data["stop_names"]
        )
        
        # Save solution
        self.save_solution(solution)
        return solution
    
    def save_solution(self, solution, filename="optimized_solution.json"):
        """Save optimization results"""
        filepath = os.path.join(self.data_dir, filename)
        os.makedirs(self.data_dir, exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(solution, f, indent=2)
        
        print(f"✓ Solution saved to {filename}")
        
        # Also create summary report
        self.create_summary_report(solution)
    
    def create_summary_report(self, solution):
        """Create human-readable summary"""
        if "error" in solution:
            return
            
        summary = []
        summary.append("BUS ROUTE OPTIMIZATION RESULTS")
        summary.append("=" * 40)
        summary.append(f"Total Optimization Time: {solution['total_time']} minutes")
        summary.append("")
        
        for route in solution["routes"]:
            summary.append(f"Bus {route['bus_id']} ({route['route_name']}):")
            summary.append(f"  Students: {route['total_students']} ({route['capacity_utilization']})")
            summary.append(f"  Travel Time: {route['total_time']} minutes")
            summary.append("  Route:")
            
            for stop in route["stops"]:
                if stop["students"] > 0:
                    summary.append(f"    → {stop['stop_name']} ({stop['students']} students)")
                else:
                    summary.append(f"    → {stop['stop_name']}")
            summary.append("")
        
        # Save summary
        summary_path = os.path.join(self.data_dir, "optimization_summary.txt")
        with open(summary_path, 'w') as f:
            f.write("\n".join(summary))
        
        print("✓ Summary report created")

def main():
    """Main execution function"""
    integrator = DataIntegrator()
    
    print("OR-Tools Integration Ready!")
    print("Checking for data files...")
    
    # Try to run optimization
    solution = integrator.run_optimization()
    
    if solution:
        print("\n🎉 Optimization completed successfully!")
        print("Check ./data/ for results:")
        print("  - optimized_solution.json")
        print("  - optimization_summary.txt")
    else:
        print("\n⏳ Ready to process data once available")
        print("Expected files:")
        print("  - ./data/route_data.json (from Member 1)")
        print("  - ./data/time_matrix.json (from Member 2)")

if __name__ == "__main__":
    main()
