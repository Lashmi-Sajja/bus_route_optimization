"""
Data loader module for bus optimization.
Loads and processes CSV data files for routing optimization.
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Tuple, Any

logger = logging.getLogger(__name__)


class BusDataLoader:
    """Loads and processes bus routing data from CSV files."""
    
    def __init__(self, data_path: str = "/home/admin-cse/Desktop/wings_bus/bus_optimisation/OR_Tools/durga/data"):
        self.data_path = data_path
        self.locations_df = None
        self.students_df = None
        self.edge_costs_df = None
        
    def load_all_data(self) -> Dict[str, Any]:
        """Load all data files and return structured data for OR-Tools."""
        try:
            # Load CSV files
            self.locations_df = pd.read_csv(f"{self.data_path}/locations_with_coords.csv")
            self.students_df = pd.read_csv(f"{self.data_path}/student_data.csv")
            self.edge_costs_df = pd.read_csv(f"{self.data_path}/filtered_edge_costs.csv")
            
            logger.info(f"Loaded {len(self.locations_df)} locations, {len(self.students_df)} students")
            
            # Process data for OR-Tools
            data = {
                'locations': self._process_locations(),
                'demands': self._calculate_demands(),
                'distance_matrix': self._build_distance_matrix(),
                'time_matrix': self._build_time_matrix(),
                'vehicle_capacities': [50, 50, 50],  # Default capacities
                'num_vehicles': 3,
                'depot': 0
            }
            
            return data
            
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise
    
    def _process_locations(self) -> List[Dict[str, Any]]:
        """Process locations data."""
        locations = []
        for _, row in self.locations_df.iterrows():
            locations.append({
                'id': row['id'],
                'name': row['name'],
                'latitude': row['latitude'],
                'longitude': row['longitude']
            })
        return locations
    
    def _calculate_demands(self) -> List[int]:
        """Calculate demand (number of students) at each location."""
        # Count students per halt/location
        halt_counts = self.students_df['halt'].value_counts().to_dict()
        
        # Create demand array matching locations
        demands = [0] * len(self.locations_df)  # Start with zero demand
        
        # Map halt names to location names and set demands
        for i, location in enumerate(self.locations_df['name']):
            # Try exact match first
            if location in halt_counts:
                demands[i] = halt_counts[location]
            else:
                # Try partial matching for similar names
                for halt, count in halt_counts.items():
                    if halt.lower() in location.lower() or location.lower() in halt.lower():
                        demands[i] = count
                        break
        
        logger.info(f"Total students to transport: {sum(demands)}")
        return demands
    
    def _build_distance_matrix(self) -> List[List[float]]:
        """Build distance matrix from edge costs data."""
        n_locations = len(self.locations_df)
        distance_matrix = [[float('inf')] * n_locations for _ in range(n_locations)]
        
        # Set diagonal to 0
        for i in range(n_locations):
            distance_matrix[i][i] = 0.0
        
        # Fill matrix from edge costs
        for _, row in self.edge_costs_df.iterrows():
            node1_id = int(row['node1_id']) - 1  # Convert to 0-based index
            node2_id = int(row['node2_id']) - 1
            distance = float(row['distance_km'])
            
            if 0 <= node1_id < n_locations and 0 <= node2_id < n_locations:
                distance_matrix[node1_id][node2_id] = distance
                distance_matrix[node2_id][node1_id] = distance  # Symmetric
        
        # Replace inf with large number for unreachable locations
        for i in range(n_locations):
            for j in range(n_locations):
                if distance_matrix[i][j] == float('inf'):
                    distance_matrix[i][j] = 999.0
        
        return distance_matrix
    
    def _build_time_matrix(self) -> List[List[float]]:
        """Build time matrix from edge costs data."""
        n_locations = len(self.locations_df)
        time_matrix = [[0.0] * n_locations for _ in range(n_locations)]
        
        # Fill matrix from edge costs
        for _, row in self.edge_costs_df.iterrows():
            node1_id = int(row['node1_id']) - 1
            node2_id = int(row['node2_id']) - 1
            time = float(row['travel_time_minutes'])
            
            if 0 <= node1_id < n_locations and 0 <= node2_id < n_locations:
                time_matrix[node1_id][node2_id] = time
                time_matrix[node2_id][node1_id] = time
        
        return time_matrix
    
    def get_location_name(self, location_id: int) -> str:
        """Get location name by ID."""
        if 0 <= location_id < len(self.locations_df):
            return self.locations_df.iloc[location_id]['name']
        return f"Location {location_id}"
    
    def print_data_summary(self):
        """Print summary of loaded data."""
        if self.locations_df is not None:
            print(f"=== DATA SUMMARY ===")
            print(f"Locations: {len(self.locations_df)}")
            print(f"Students: {len(self.students_df)}")
            print(f"Edge connections: {len(self.edge_costs_df)}")
            
            # Show top locations by student count
            halt_counts = self.students_df['halt'].value_counts().head(10)
            print(f"\nTop 10 locations by student count:")
            for halt, count in halt_counts.items():
                print(f"  {halt}: {count} students")
