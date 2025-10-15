"""Student allocation data loader for drop-off system"""
import pandas as pd
import json
from typing import Dict, List, Tuple
from pathlib import Path

class StudentAllocationLoader:
    def __init__(self, data_path: str = None):
        self.data_path = data_path or "../../bus_optimizer/data"
    
    def load_student_allocations(self) -> Dict[str, str]:
        """Load student to stop allocations"""
        # For now, generate from existing data structure
        # In production, this would load from student database
        student_data_path = Path(self.data_path) / "final_model_data.json"
        
        try:
            with open(student_data_path) as f:
                data = json.load(f)
            
            # Extract stops and demands
            stops = data.get('stops', [])
            demands = data.get('demands', [])
            
            # Generate student allocations based on demand
            student_allocations = {}
            student_id = 1
            
            for i, (stop, demand) in enumerate(zip(stops, demands)):
                if demand > 0:  # Skip depot (demand = 0)
                    for _ in range(demand):
                        student_allocations[f"STU_{student_id:03d}"] = stop
                        student_id += 1
            
            return student_allocations
            
        except FileNotFoundError:
            # Fallback: generate sample data
            return self._generate_sample_allocations()
    
    def load_stop_coordinates(self) -> Dict[str, Tuple[float, float]]:
        """Load stop coordinates"""
        coords_path = Path(self.data_path) / "locations_with_coords.csv"
        
        try:
            df = pd.read_csv(coords_path)
            return dict(zip(df['Location'], zip(df['Latitude'], df['Longitude'])))
        except FileNotFoundError:
            return self._generate_sample_coordinates()
    
    def load_travel_matrix(self) -> Dict[Tuple[str, str], float]:
        """Load travel time matrix"""
        matrix_path = Path(self.data_path) / "time_matrix.json"
        
        try:
            with open(matrix_path) as f:
                data = json.load(f)
            
            travel_times = {}
            locations = data['locations']
            matrix = data['matrix']
            
            for i, from_loc in enumerate(locations):
                for j, to_loc in enumerate(locations):
                    travel_times[(from_loc, to_loc)] = matrix[i][j]
            
            return travel_times
        except FileNotFoundError:
            return {}
    
    def _generate_sample_allocations(self) -> Dict[str, str]:
        """Generate sample student allocations for testing"""
        stops = [
            "LANGAR HOUSE", "LINGAMPALLY X ROADS", "PATANCHERU", 
            "MIYAPUR X ROADS", "KUKATPALLY", "JNTU"
        ]
        
        allocations = {}
        for i in range(1, 101):  # 100 sample students
            stop = stops[i % len(stops)]
            allocations[f"STU_{i:03d}"] = stop
        
        return allocations
    
    def _generate_sample_coordinates(self) -> Dict[str, Tuple[float, float]]:
        """Generate sample coordinates for testing"""
        return {
            "COLLEGE CAMPUS": (17.5449, 78.5718),  # BVRITH depot
            "LANGAR HOUSE": (17.4239, 78.4738),
            "LINGAMPALLY X ROADS": (17.4967, 78.3908),
            "PATANCHERU": (17.5344, 78.2633),
            "MIYAPUR X ROADS": (17.5074, 78.3667),
            "KUKATPALLY": (17.4851, 78.4056),
            "JNTU": (17.4924, 78.3918)
        }
