import unittest

from src.models.models import Stop, Bus
from src.algorithms.ortools_solver import CVRPSolver


class TestCVRPSolver(unittest.TestCase):
    
    def test_simple_case(self):
        """Test solver with a simple 2-stop, 1-bus scenario"""
        # Create test data
        stops = [
            Stop(id=1, name="Stop1", demand=20, latitude=0.0, longitude=0.0),
            Stop(id=2, name="Stop2", demand=15, latitude=0.1, longitude=0.1)
        ]
        
        buses = [
            Bus(id=0, capacity=50)
        ]
        
        # Simple distance matrix: depot at (0,0), two stops
        distance_matrix = [
            [0.0, 1.0, 2.0],  # From depot
            [1.0, 0.0, 1.5],  # From stop 1
            [2.0, 1.5, 0.0]   # From stop 2
        ]
        
        # Solve
        solver = CVRPSolver(stops, buses, distance_matrix)
        solution = solver.solve()
        
        # Validate solution
        self.assertGreater(solution.total_buses_used, 0, "Should use at least one bus")
        self.assertLessEqual(solution.total_buses_used, len(buses), "Should not exceed available buses")
        
        # Check capacity constraints
        for route in solution.routes:
            self.assertLessEqual(route.total_demand, buses[route.bus_id].capacity, 
                               f"Route {route.bus_id} exceeds capacity")
        
        # Check all stops are covered
        covered_stops = set()
        for route in solution.routes:
            for stop in route.stops:
                covered_stops.add(stop.id)
        
        expected_stops = {stop.id for stop in stops}
        self.assertEqual(covered_stops, expected_stops, "All stops should be covered")


if __name__ == "__main__":
    unittest.main()
