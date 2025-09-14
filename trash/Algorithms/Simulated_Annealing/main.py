from Algorithms.Simulated_Annealing.src.data_loader import DataLoader
from Algorithms.Simulated_Annealing.src.solver import SASolver
import json

def run():
    """Main function to run the SA solver and save the results."""
    # 1. Load Data
    data_loader = DataLoader(
        network_file_path='data_foundation/unified_bus_network.json',
        stops_file_path='Algorithms/MILP/data/input/stops.csv'
    )
    network_data = data_loader.get_network_data()

    if not network_data:
        print("Halting execution due to data loading errors.")
        return

    # 2. Initialize Solver with parameters
    # These parameters will need to be tuned.
    sa_solver = SASolver(
        network_data=network_data,
        initial_temp=1000.0,
        final_temp=0.1,
        cooling_rate=0.995
    )

    # 3. Run the solver
    print("Starting Simulated Annealing solver...")
    final_solution = sa_solver.solve()
    print(f"Solver finished. Final solution cost: {final_solution.cost:.2f}")

    # 4. Save the output
    output_data = {
        "solution_cost": final_solution.cost,
        "routes": [
            {
                "bus_id": r.bus_id,
                "stops": r.stops,
                "load": r.load,
                "travel_time": r.travel_time
            } for r in final_solution.routes
        ]
    }

    output_path = 'Algorithms/Simulated_Annealing/output/sa_solution.json'
    with open(output_path, 'w') as f:
        json.dump(output_data, f, indent=2)
    
    print(f"Solution saved to {output_path}")

if __name__ == "__main__":
    run()
