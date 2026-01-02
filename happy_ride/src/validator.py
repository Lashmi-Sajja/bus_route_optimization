import os
import json
import pandas as pd
from typing import Dict, List, Tuple

class SystemValidator:
    """
    Performs comprehensive validation of the system's output and internal consistency.
    """
    def __init__(self, optimization_data: Dict, optimized_solution: Dict, student_assignments: List[Dict], output_dir="output"):
        """
        Initializes the SystemValidator.

        Args:
            optimization_data (Dict): The data from the DataProcessor.
            optimized_solution (Dict): The optimized routes from the RouteOptimizer.
            student_assignments (List[Dict]): The student assignment data.
            output_dir (str): The base output directory (e.g., "output").
        """
        self.optimization_data = optimization_data
        self.optimized_solution = optimized_solution
        self.student_assignments = student_assignments
        self.output_dir = output_dir
        self.reports_dir = os.path.join(output_dir, "reports")
        self.route_maps_dir = os.path.join(output_dir, "route_maps")
        self.inv_stop_mapping = {v: k for k, v in optimization_data['stop_mapping'].items()}
        self.all_student_ids = {s['student_id'] for students in optimization_data['students_by_stop'].values() for s in students}
        self.validation_errors = []

    def _add_error(self, message: str):
        self.validation_errors.append(message)
        print(f"❌ Validation Error: {message}")

    def verify_all_students_assigned(self) -> bool:
        """
        Verifies that all students from the input data have been assigned to a bus.
        """
        assigned_student_ids = {s['student_id'] for s in self.student_assignments}
        unassigned_students = self.all_student_ids - assigned_student_ids
        
        if unassigned_students:
            self._add_error(f"{len(unassigned_students)} students unassigned: {list(unassigned_students)[:5]}...")
            return False
        print("✅ All students verified as assigned.")
        return True

    def check_capacity_constraints(self) -> bool:
        """
        Checks if the capacity constraints are respected for each bus.
        """
        buses_over_capacity = False
        for bus_id, route_info in self.optimized_solution['routes'].items():
            assigned_students_on_bus = [s for s in self.student_assignments if s['bus_id'] == bus_id]
            current_load = len(assigned_students_on_bus)
            bus_capacity = route_info['capacity']
            
            if current_load > bus_capacity:
                self._add_error(f"Bus {bus_id} is over capacity: {current_load} students > {bus_capacity} capacity.")
                buses_over_capacity = True
        
        if not buses_over_capacity:
            print("✅ Capacity constraints respected for all buses.")
        return not buses_over_capacity

    def validate_route_logical_sequencing(self) -> bool:
        """
        Validates the logical sequencing of routes (starts/ends at depot, no isolated stops).
        """
        depot_name = self.inv_stop_mapping[self.optimization_data['depot_index']]
        logical_sequencing_valid = True
        
        for bus_id, route_info in self.optimized_solution['routes'].items():
            stops_indices = route_info['stops']
            if not stops_indices:
                continue # Empty route, no sequencing to check

            # Check if route starts and ends at depot
            if self.inv_stop_mapping[stops_indices[0]] != depot_name:
                self._add_error(f"Bus {bus_id} route does not start at depot ({depot_name}).")
                logical_sequencing_valid = False
            if self.inv_stop_mapping[stops_indices[-1]] != depot_name:
                self._add_error(f"Bus {bus_id} route does not end at depot ({depot_name}).")
                logical_sequencing_valid = False
            
            # Check for consecutive identical stops (should ideally not happen unless depot return)
            for i in range(len(stops_indices) - 1):
                if stops_indices[i] == stops_indices[i+1] and self.inv_stop_mapping[stops_indices[i]] != depot_name:
                    self._add_error(f"Bus {bus_id} has consecutive identical non-depot stops: {self.inv_stop_mapping[stops_indices[i]]}.")
                    logical_sequencing_valid = False
        
        if logical_sequencing_valid:
            print("✅ Route logical sequencing validated.")
        return logical_sequencing_valid

    def validate_output_integrity(self) -> bool:
        """
        Checks the existence and basic integrity of generated output files.
        """
        output_integrity_valid = True
        
        # Check reports files
        reports_files = [
            os.path.join(self.reports_dir, "student_assignments.csv"),
            os.path.join(self.reports_dir, "route_summary.csv"),
            os.path.join(self.reports_dir, "optimized_routes.json")
        ]
        for f_path in reports_files:
            if not os.path.exists(f_path):
                self._add_error(f"Missing report file: {f_path}")
                output_integrity_valid = False
            elif os.path.getsize(f_path) == 0:
                self._add_error(f"Empty report file: {f_path}")
                output_integrity_valid = False
        
        # Check route map images
        generated_maps_count = 0
        for bus_id in self.optimized_solution['routes'].keys():
            file_path = os.path.join(self.route_maps_dir, f"bus_{bus_id}_route.png")
            if os.path.exists(file_path):
                generated_maps_count += 1
            else:
                # Only raise error if it's not an empty route that was skipped
                if len(self.optimized_solution['routes'][bus_id]['stops']) > 2:
                    self._add_error(f"Missing route map image for Bus {bus_id}: {file_path}")
                    output_integrity_valid = False

        if generated_maps_count == 0 and len([r for r in self.optimized_solution['routes'].values() if len(r['stops']) > 2]) > 0:
             self._add_error("No route map images were generated for non-empty routes.")
             output_integrity_valid = False
        elif generated_maps_count > 0:
             print(f"✅ {generated_maps_count} route map images verified.")
        
        if output_integrity_valid:
            print("✅ Output file integrity validated.")
        return output_integrity_valid
    
    def run_all_validations(self) -> bool:
        """
        Runs all defined validation checks.
        """
        print("\nStarting system validation...")
        results = [
            self.verify_all_students_assigned(),
            self.check_capacity_constraints(),
            self.validate_route_logical_sequencing(),
            self.validate_output_integrity()
        ]
        
        if all(results):
            print("✅ All system validation checks passed!")
            return True
        else:
            print(f"❌ System validation failed with {len(self.validation_errors)} errors.")
            return False
