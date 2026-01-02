import pandas as pd
from typing import Dict, List

class StudentAssigner:
    """
    Assigns students to buses based on optimized routes.
    """
    def __init__(self, optimization_data: Dict, optimized_routes: Dict):
        """
        Initializes the StudentAssigner.

        Args:
            optimization_data (Dict): The data from the DataProcessor.
            optimized_routes (Dict): The optimized routes from the RouteOptimizer.
        """
        self.students_by_stop = optimization_data['students_by_stop']
        self.all_stops = optimization_data['all_stops']
        self.optimized_routes = optimized_routes['routes']
        self.stop_mapping = optimization_data['stop_mapping']
        
    def assign_students(self) -> (List[Dict], List[str]):
        """
        Assigns students to routes and checks for unassigned students.

        Returns:
            Tuple[List[Dict], List[str]]: A tuple containing the list of student
            assignments and a list of unassigned student IDs.
        """
        assignments = []
        assigned_student_ids = set()
        
        # Create an inverted stop mapping for easy lookup
        inv_stop_mapping = {v: k for k, v in self.stop_mapping.items()}

        for bus_id, route_info in self.optimized_routes.items():
            # Create a copy of the list of students for each stop to avoid issues with aliasing
            students_at_stop_copy = {stop: list(students) for stop, students in self.students_by_stop.items()}

            for stop_idx in route_info['stops']:
                stop_name = inv_stop_mapping.get(stop_idx)
                if not stop_name or stop_name not in students_at_stop_copy:
                    continue

                # Assign students who have not been assigned yet
                students_to_assign = [s for s in students_at_stop_copy[stop_name] if s['student_id'] not in assigned_student_ids]
                
                for student in students_to_assign:
                    assignments.append({
                        'student_id': student['student_id'],
                        'student_name': student['student_name'],
                        'pickup_location': stop_name,
                        'bus_id': bus_id # bus_id is now 1-indexed from optimized_routes
                    })
                    assigned_student_ids.add(student['student_id'])
        
        # Verify that all students have been assigned
        all_student_ids = set()
        for stop_students in self.students_by_stop.values():
            for student in stop_students:
                all_student_ids.add(student['student_id'])
        
        unassigned_students = list(all_student_ids - assigned_student_ids)
        
        return assignments, unassigned_students