"""
Integration tests for complete pipeline
"""

import unittest
import json
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))
from main import main, validate_all_buses_used

class TestIntegration(unittest.TestCase):

    def setUp(self):
        # Ensure a clean state for each test
        self.output_file = Path("results/optimized_routes.json")
        if self.output_file.exists():
            self.output_file.unlink()

    def test_complete_pipeline(self):
        """Test end-to-end pipeline with constraint validation"""
        
        # 1. Run the main pipeline
        solution = main()
        
        # 2. Test solver execution and output file creation
        self.assertIsNotNone(solution, "Main pipeline should return a solution")
        self.assertTrue(self.output_file.exists(), "Optimized routes file should be created")
        
        with open(self.output_file, 'r') as f:
            formatted_solution = json.load(f)

        # 3. Test constraint satisfaction
        self.assert_all_buses_used(formatted_solution)
        self.assert_capacity_constraints(formatted_solution)
        self.assert_all_stops_served(formatted_solution)
        
        # 4. Test output format
        self.assert_output_format_compliance(formatted_solution)
        
        print("✅ All integration tests passed")

    def assert_all_buses_used(self, solution):
        """Critical test: Ensure all 15 buses are used"""
        buses_used = solution['summary']['total_buses_used']
        self.assertEqual(buses_used, 15, f"Expected 15 buses, got {buses_used}")

    def assert_capacity_constraints(self, solution):
        """Ensure no bus exceeds its capacity"""
        for route in solution['optimized_routes']:
            bus_id = route['bus_id']
            students_served = route['students_served']
            # Assuming a fixed capacity of 50 for all buses for now
            # In a real scenario, this would come from the data model
            self.assertLessEqual(students_served, 50, f"Bus {bus_id} exceeded capacity")

    def assert_all_stops_served(self, solution):
        """Ensure all stops with demand are served"""
        # This requires knowing the original demands, which isn't directly in the solution
        # For now, we'll just check if routes have stops
        total_stops_in_routes = sum(len(route['stops']) - 2 for route in solution['optimized_routes']) # -2 for depot
        self.assertGreater(total_stops_in_routes, 0, "No stops appear to be served")
        # A more robust test would compare against the initial demand data

    def assert_output_format_compliance(self, solution):
        """Ensure the output solution adheres to the defined schema (simplified check)"""
        self.assertIn('optimized_routes', solution)
        self.assertIsInstance(solution['optimized_routes'], list)
        self.assertIn('summary', solution)
        self.assertIsInstance(solution['summary'], dict)
        
        if solution['optimized_routes']:
            first_route = solution['optimized_routes'][0]
            self.assertIn('route_id', first_route)
            self.assertIn('bus_id', first_route)
            self.assertIn('stops', first_route)
            self.assertIn('total_time', first_route)
            self.assertIn('students_served', first_route)
            self.assertIn('capacity_utilization', first_route)

if __name__ == '__main__':
    unittest.main()