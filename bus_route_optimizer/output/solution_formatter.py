"""
Solution Formatter - Person 3
Format solver output into standardized structure
"""

import sys
sys.path.append('../solver')
from demo_solver import VRPSolverDemo

def format_solver_output():
    """Get solution from Person 1's solver and format it."""
    solver = VRPSolverDemo('../OR_Tools/final_model_data.json')
    solution = solver.generate_mock_solution()
    
    # Add coordinates to routes
    for route in solution["optimized_routes"]:
        route["coordinates"] = _get_coordinates(route["stops"])
    
    return solution

def _get_coordinates(stops):
    """Get coordinates for route stops."""
    # Mock coordinates - replace with real data when available
    coords = []
    for stop in stops:
        coords.append([17.4 + len(stop) * 0.001, 78.4 + len(stop) * 0.001])
    return coords
    
    def create_mock_solution(self) -> Dict:
        """Create mock solution for testing visualization integration."""
        return {
            "optimized_routes": [
                {
                    "route_id": "Route_1",
                    "bus_id": "Bus1",
                    "stops": ["BVRITH", "CHANDANAGAR", "MIYAPUR", "BVRITH"],
                    "total_time": 45,
                    "students_served": 38,
                    "capacity_utilization": 0.76,
                    "coordinates": [[17.4065, 78.4772], [17.4239, 78.3910], [17.4378, 78.3498], [17.4065, 78.4772]]
                }
            ],
            "summary": {
                "total_buses_used": 8,
                "total_time": 320,
                "total_students": 450,
                "average_route_time": 40
            }
        }

if __name__ == "__main__":
    formatter = SolutionFormatter()
    mock_solution = formatter.create_mock_solution()
    formatter.export_to_json(mock_solution, "mock_solution.json")
    print("Mock solution created for testing")
