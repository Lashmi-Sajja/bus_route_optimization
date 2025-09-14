from .utils.data_loader import DataLoader
from .utils.solution_writer import SolutionWriter
from .utils.visualizer import RouteVisualizer
from .utils.html_viewer import HTMLViewer
from .algorithms.ortools_solver import CVRPSolver
from .models.models import Solution
import json


def main():
    try:
        print("Loading data...")
        loader = DataLoader()
        
        # Load stops and distance matrix
        stops = loader.load_stops()
        distance_matrix = loader.load_distance_matrix()
        buses = loader.create_fleet()
        depot_location = loader.get_depot_location()
        
        # Validate data consistency
        loader.validate_data_consistency(stops, distance_matrix)
        
        print(f"Loaded {len(stops)} stops and {len(buses)} buses")
        
        # Solve CVRP
        print("Solving CVRP...")
        solver = CVRPSolver(stops, buses, distance_matrix)
        solution = solver.solve()
        
        # Print results
        if solution.total_buses_used > 0:
            # Create visualizer
            visualizer = RouteVisualizer()
            
            # Show summary table
            visualizer.create_summary_table(solution)
            
            print(f"\nSolution found:")
            print(f"Total buses used: {solution.total_buses_used}")
            print(f"Total distance: {solution.total_distance:.2f} km")
            
            # Save solution to file
            writer = SolutionWriter()
            filepath = writer.save_solution(solution)
            print(f"Solution saved to: {filepath}")
            
            # Create visualization
            viz_path = filepath.replace('.json', '_routes.png')
            visualizer.plot_routes(solution, stops, viz_path, depot_location)
            
            # Create individual route graphs
            individual_dir = filepath.replace('.json', '_individual_routes')
            visualizer.plot_individual_routes(solution, stops, individual_dir, depot_location)
            
            # Create interactive HTML map
            html_viewer = HTMLViewer()
            html_path = filepath.replace('.json', '_map.html')
            html_viewer.create_interactive_map(solution, stops, html_path, depot_location)
        else:
            print("No solution found!")
            
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
