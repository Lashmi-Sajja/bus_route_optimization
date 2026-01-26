import pandas as pd
import yaml
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import os

class DataProcessor:
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)
        self.students_file = self.data_dir / "cleaned_students.csv"
        self.fleet_config_file = self.data_dir / "fleet_config.yaml"
        self.routes_dir = self.data_dir / "routes"
        
    def load_student_data(self) -> pd.DataFrame:
        """Load cleaned student data from CSV"""
        return pd.read_csv(self.students_file)
    
    def load_fleet_config(self) -> Dict:
        """Load fleet configuration from YAML"""
        with open(self.fleet_config_file, 'r') as f:
            return yaml.safe_load(f)
    
    def load_existing_routes(self) -> Dict[int, List[str]]:
        """Load existing route structures from route files"""
        routes = {}
        
        for route_file in self.routes_dir.glob("Route *.csv"):
            route_num = int(route_file.stem.split()[-1])
            
            with open(route_file, 'r') as f:
                lines = f.readlines()
            
            stops = []
            for line in lines[1:]:  # Skip header line
                if line.strip() and ',' in line:
                    # Handle quoted stops with commas
                    if line.startswith('"'):
                        stop = line.split('",')[0].strip('"')
                    else:
                        stop = line.split(',')[0].strip()
                    
                    if stop and stop != "COLLEGE CAMPUS":
                        stops.append(stop)
            
            routes[route_num] = stops
        
        return routes
    
    def extract_all_unique_stops(self, students_df: pd.DataFrame, existing_routes: Dict) -> List[str]:
        """Extract all unique stops from both student data and existing routes"""
        student_stops = set(students_df['pickup_location'].unique())
        
        route_stops = set()
        for stops in existing_routes.values():
            route_stops.update(stops)
        
        # Combine and add college as depot
        all_stops = student_stops.union(route_stops)
        all_stops.add("COLLEGE CAMPUS")
        
        return sorted(list(all_stops))
    
    def create_stop_mapping(self, stops: List[str]) -> Dict[str, int]:
        """Create mapping from stop names to indices"""
        return {stop: idx for idx, stop in enumerate(stops)}
    
    def create_travel_time_matrix(self, stops: List[str], existing_routes: Dict) -> np.ndarray:
        """Create travel time matrix using OSRM"""
        print(f"Generating OSRM time matrix for {len(stops)} stops...")
        try:
            from .time_matrix_generator import TimeMatrixGenerator
            generator = TimeMatrixGenerator()
            return generator.generate_time_matrix(stops)
        except Exception as e:
            print(f"OSRM failed: {e}")
            raise Exception(f"OSRM integration required but failed: {e}")
    
    def _create_estimated_matrix(self, stops: List[str], existing_routes: Dict) -> np.ndarray:
        """Fallback method using existing route sequences"""
        n = len(stops)
        stop_to_idx = self.create_stop_mapping(stops)
        
        # Initialize with large travel times (in minutes)
        matrix = np.full((n, n), 999, dtype=int)
        np.fill_diagonal(matrix, 0)
        
        # Use existing routes to set realistic travel times
        for route_stops in existing_routes.values():
            for i in range(len(route_stops) - 1):
                stop1, stop2 = route_stops[i], route_stops[i + 1]
                if stop1 in stop_to_idx and stop2 in stop_to_idx:
                    idx1, idx2 = stop_to_idx[stop1], stop_to_idx[stop2]
                    # Sequential travel time: 3-5 minutes between consecutive stops
                    matrix[idx1][idx2] = matrix[idx2][idx1] = (i + 1) * 3 + 2
        
        # Fill remaining with estimated travel times
        for i in range(n):
            for j in range(i + 1, n):
                if matrix[i][j] == 999:
                    # Estimate: 5 minutes base + 2 minutes per stop difference
                    matrix[i][j] = matrix[j][i] = abs(i - j) * 2 + 5
        
        return matrix
    
    def group_students_by_stop(self, students_df: pd.DataFrame) -> Dict[str, List[Dict]]:
        """Group students by their pickup locations"""
        grouped = {}
        for _, row in students_df.iterrows():
            stop = row['pickup_location']
            if stop not in grouped:
                grouped[stop] = []
            grouped[stop].append({
                'student_id': row['student_id'],
                'student_name': row['student_name']
            })
        return grouped
    
    def validate_data_integrity(self, students_df: pd.DataFrame, fleet_config: Dict) -> List[str]:
        """Validate data integrity and constraints"""
        issues = []
        
        if students_df.empty:
            issues.append("No student data found")
        
        missing_data = {
            'IDs': students_df['student_id'].isnull().sum(),
            'names': students_df['student_name'].isnull().sum(),
            'stops': students_df['pickup_location'].isnull().sum()
        }
        
        for field, count in missing_data.items():
            if count > 0:
                issues.append(f"{count} students missing {field}")
        
        # Check capacity
        total_capacity = sum(bus['seat_capacity'] for bus in fleet_config['buses'])
        if len(students_df) > total_capacity:
            issues.append(f"Insufficient capacity: {len(students_df)} students, {total_capacity} seats")
        
        return issues
    
    def create_optimization_data(self) -> Dict:
        """Create structured data for route optimization"""
        students_df = self.load_student_data()
        fleet_config = self.load_fleet_config()
        existing_routes = self.load_existing_routes()
        
        # Validate data
        issues = self.validate_data_integrity(students_df, fleet_config)
        if issues:
            raise ValueError(f"Data validation failed: {'; '.join(issues)}")
        
        # Process stops and mappings
        all_stops = self.extract_all_unique_stops(students_df, existing_routes)
        stop_mapping = self.create_stop_mapping(all_stops)
        distance_matrix = self.create_travel_time_matrix(all_stops, existing_routes)
        students_by_stop = self.group_students_by_stop(students_df)
        
        # Create demands (students per stop)
        demands = [len(students_by_stop.get(stop, [])) for stop in all_stops]
        
        # Set depot as college campus
        depot_idx = stop_mapping.get("COLLEGE CAMPUS", 0)
        
        return {
            'students_df': students_df,
            'all_stops': all_stops,
            'stop_mapping': stop_mapping,
            'travel_time_matrix': distance_matrix,
            'students_by_stop': students_by_stop,
            'demands': demands,
            'bus_capacities': [bus['seat_capacity'] for bus in fleet_config['buses']],
            'num_buses': len(fleet_config['buses']),
            'depot_index': depot_idx,
            'existing_routes': existing_routes,
            'total_students': len(students_df)
        }
    
    def get_summary_stats(self) -> Dict:
        """Get comprehensive summary statistics"""
        students_df = self.load_student_data()
        fleet_config = self.load_fleet_config()
        existing_routes = self.load_existing_routes()
        all_stops = self.extract_all_unique_stops(students_df, existing_routes)
        students_by_stop = self.group_students_by_stop(students_df)
        
        return {
            'total_students': len(students_df),
            'unique_stops_from_students': len(students_df['pickup_location'].unique()),
            'total_unique_stops': len(all_stops),
            'existing_routes_count': len(existing_routes),
            'total_buses': len(fleet_config['buses']),
            'total_capacity': sum(bus['seat_capacity'] for bus in fleet_config['buses']),
            'capacity_utilization': len(students_df) / sum(bus['seat_capacity'] for bus in fleet_config['buses']) * 100,
            'avg_students_per_stop': len(students_df) / len([s for s in students_by_stop if students_by_stop[s]]),
            'stops_with_students': len([s for s in students_by_stop if students_by_stop[s]])
        }
