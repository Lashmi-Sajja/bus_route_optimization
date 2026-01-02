import os
import json
import pandas as pd
from typing import Dict, List

class Reporter:
    """
    Generates various output reports from the optimization results.
    """
    def __init__(self, optimization_data: Dict, optimized_solution: Dict, student_assignments: List[Dict], output_dir="output/reports"):
        """
        Initializes the Reporter.

        Args:
            optimization_data (Dict): Data from the DataProcessor.
            optimized_solution (Dict): The optimized routes from the RouteOptimizer.
            student_assignments (List[Dict]): The student assignment data.
            output_dir (str): Directory to save the reports.
        """
        self.optimization_data = optimization_data
        self.optimized_solution = optimized_solution
        self.student_assignments = student_assignments
        self.output_dir = output_dir

        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def generate_reports(self):
        """
        Generates all output reports.
        """
        print(f"Generating reports in '{self.output_dir}'...")
        self.generate_student_assignments_csv()
        self.generate_route_summary_csv()
        self.generate_optimized_routes_json()

    def generate_student_assignments_csv(self):
        """
        Generates a CSV file of student assignments.
        """
        df = pd.DataFrame(self.student_assignments)
        file_path = os.path.join(self.output_dir, "student_assignments.csv")
        df.to_csv(file_path, index=False)
        print(f"   - Saved student assignments to {file_path}")

    def generate_route_summary_csv(self):
        """
        Generates a CSV file with a summary of each route.
        """
        summary_data = []
        routes = self.optimized_solution['routes']
        for bus_id, route_info in routes.items():
            capacity = route_info['capacity']
            load = route_info['load']
            capacity_usage = (load / capacity) * 100 if capacity > 0 else 0
            
            summary_data.append({
                'bus_id': bus_id,
                'num_stops': len(route_info['stops']),
                'travel_time_minutes': route_info['travel_time'],
                'num_students': load,
                'capacity': capacity,
                'capacity_usage_percent': round(capacity_usage, 2)
            })
            
        df = pd.DataFrame(summary_data)
        file_path = os.path.join(self.output_dir, "route_summary.csv")
        df.to_csv(file_path, index=False)
        print(f"   - Saved route summary to {file_path}")

    def generate_optimized_routes_json(self):
        """
        Generates a JSON file with detailed route information, including student lists.
        """
        routes_output = {}
        inv_stop_mapping = {v: k for k, v in self.optimization_data['stop_mapping'].items()}
        
        # Group students by bus
        students_by_bus = {}
        for assignment in self.student_assignments:
            bus_id = assignment['bus_id']
            if bus_id not in students_by_bus:
                students_by_bus[bus_id] = []
            students_by_bus[bus_id].append(assignment)
            
        for bus_id, route_info in self.optimized_solution['routes'].items():
            stops_details = []
            for stop_idx in route_info['stops']:
                stop_name = inv_stop_mapping.get(stop_idx)
                
                students_at_stop = [
                    s for s in students_by_bus.get(bus_id, []) 
                    if s['pickup_location'] == stop_name
                ]
                
                stops_details.append({
                    'stop_name': stop_name,
                    'students': students_at_stop
                })

            routes_output[bus_id] = {
                'travel_time_minutes': route_info['travel_time'],
                'num_students': route_info['load'],
                'capacity': route_info['capacity'],
                'stops': stops_details
            }
            
        file_path = os.path.join(self.output_dir, "optimized_routes.json")
        with open(file_path, 'w') as f:
            json.dump(routes_output, f, indent=4)
        print(f"   - Saved optimized routes JSON to {file_path}")