"""
Data loading and preprocessing module for bus route optimization.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataLoader:
    """Handles loading and preprocessing of bus route optimization data."""
    
    def __init__(self, data_dir: str = "data/raw"):
        """
        Initialize DataLoader with data directory path.
        
        Args:
            data_dir: Path to the raw data directory
        """
        self.data_dir = Path(data_dir)
        self.buses_data = None
        self.stops_data = None
        self.time_matrix = None
        self.distance_matrix = None
        
    def load_buses_data(self) -> pd.DataFrame:
        """Load bus information from CSV file."""
        try:
            buses_file = self.data_dir / "buses.csv"
            if not buses_file.exists():
                # Create sample data if file doesn't exist
                self._create_sample_buses_data()
            
            self.buses_data = pd.read_csv(buses_file)
            logger.info(f"Loaded {len(self.buses_data)} buses")
            return self.buses_data
        except Exception as e:
            logger.error(f"Error loading buses data: {e}")
            raise
    
    def load_stops_data(self) -> pd.DataFrame:
        """Load stop information from CSV file."""
        try:
            stops_file = self.data_dir / "stops.csv"
            if not stops_file.exists():
                # Create sample data if file doesn't exist
                self._create_sample_stops_data()
            
            self.stops_data = pd.read_csv(stops_file)
            logger.info(f"Loaded {len(self.stops_data)} stops")
            return self.stops_data
        except Exception as e:
            logger.error(f"Error loading stops data: {e}")
            raise
    
    def load_time_matrix(self) -> np.ndarray:
        """Load travel time matrix from CSV file."""
        try:
            matrix_file = self.data_dir / "time_matrix.csv"
            if not matrix_file.exists():
                # Create sample data if file doesn't exist
                self._create_sample_time_matrix()
            
            self.time_matrix = pd.read_csv(matrix_file, index_col=0).values
            logger.info(f"Loaded time matrix of size {self.time_matrix.shape}")
            return self.time_matrix
        except Exception as e:
            logger.error(f"Error loading time matrix: {e}")
            raise
    
    def get_distance_matrix(self) -> np.ndarray:
        """
        Get or calculate distance matrix from time matrix.
        Assumes average speed for conversion if distance data not available.
        """
        if self.distance_matrix is None and self.time_matrix is not None:
            # Convert time to distance using average speed (km/h)
            avg_speed = 30  # km/h
            self.distance_matrix = self.time_matrix * (avg_speed / 60)  # Convert to km
        return self.distance_matrix
    
    def validate_data(self) -> bool:
        """Validate loaded data for consistency."""
        try:
            # Check if all required data is loaded
            if any(data is None for data in [self.buses_data, self.stops_data, self.time_matrix]):
                logger.error("Not all required data is loaded")
                return False
            
            # Check matrix dimensions
            n_stops = len(self.stops_data)
            if self.time_matrix.shape != (n_stops, n_stops):
                logger.error(f"Time matrix shape {self.time_matrix.shape} doesn't match stops count {n_stops}")
                return False
            
            # Check for negative values in time matrix
            if np.any(self.time_matrix < 0):
                logger.error("Time matrix contains negative values")
                return False
            
            # Check bus capacities
            if np.any(self.buses_data['capacity'] <= 0):
                logger.error("Some buses have invalid capacity")
                return False
            
            # Check stop student counts
            if np.any(self.stops_data['student_count'] < 0):
                logger.error("Some stops have negative student count")
                return False
            
            logger.info("Data validation passed")
            return True
        
        except Exception as e:
            logger.error(f"Error during data validation: {e}")
            return False
    
    def get_problem_data(self) -> Dict:
        """Get all data formatted for the optimization problem."""
        if not self.validate_data():
            raise ValueError("Data validation failed")
        
        return {
            'buses': self.buses_data.to_dict('records'),
            'stops': self.stops_data.to_dict('records'),
            'time_matrix': self.time_matrix,
            'distance_matrix': self.get_distance_matrix(),
            'num_buses': len(self.buses_data),
            'num_stops': len(self.stops_data)
        }
    
    def _create_sample_buses_data(self):
        """Create sample buses data for testing."""
        sample_buses = {
            'bus_id': [f'BUS_{i:03d}' for i in range(1, 6)],
            'capacity': [40, 45, 35, 50, 42],
            'depot_lat': [17.4065] * 5,  # Hyderabad coordinates
            'depot_lon': [78.4772] * 5,
            'start_time': ['07:00'] * 5,
            'end_time': ['09:00'] * 5,
            'fixed_stops': [None, None, 'STOP_001', None, None]
        }
        
        df = pd.DataFrame(sample_buses)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        df.to_csv(self.data_dir / "buses.csv", index=False)
        logger.info("Created sample buses data")
    
    def _create_sample_stops_data(self):
        """Create sample stops data for testing."""
        np.random.seed(42)  # For reproducible results
        
        # Generate stops around Hyderabad
        base_lat, base_lon = 17.4065, 78.4772
        n_stops = 15
        
        sample_stops = {
            'stop_id': [f'STOP_{i:03d}' for i in range(1, n_stops + 1)],
            'stop_name': [f'Stop {i}' for i in range(1, n_stops + 1)],
            'latitude': base_lat + np.random.uniform(-0.1, 0.1, n_stops),
            'longitude': base_lon + np.random.uniform(-0.1, 0.1, n_stops),
            'student_count': np.random.randint(5, 25, n_stops),
            'early_time': ['07:30'] * n_stops,
            'late_time': ['08:30'] * n_stops,
            'service_time': [2] * n_stops  # 2 minutes per stop
        }
        
        df = pd.DataFrame(sample_stops)
        df.to_csv(self.data_dir / "stops.csv", index=False)
        logger.info("Created sample stops data")
    
    def _create_sample_time_matrix(self):
        """Create sample time matrix for testing."""
        if self.stops_data is None:
            self.load_stops_data()
        
        n_stops = len(self.stops_data)
        
        # Create realistic time matrix based on coordinates
        time_matrix = np.zeros((n_stops, n_stops))
        
        for i in range(n_stops):
            for j in range(n_stops):
                if i != j:
                    # Calculate approximate travel time based on coordinates
                    lat1, lon1 = self.stops_data.iloc[i][['latitude', 'longitude']]
                    lat2, lon2 = self.stops_data.iloc[j][['latitude', 'longitude']]
                    
                    # Simple distance calculation (not accurate but good for testing)
                    dist = np.sqrt((lat2 - lat1)**2 + (lon2 - lon1)**2)
                    time_matrix[i][j] = max(5, dist * 1000)  # Minimum 5 minutes between stops
        
        # Make matrix symmetric and add some randomness
        time_matrix = (time_matrix + time_matrix.T) / 2
        time_matrix += np.random.uniform(0, 2, (n_stops, n_stops))
        np.fill_diagonal(time_matrix, 0)
        
        # Create DataFrame with stop IDs as indices
        df = pd.DataFrame(time_matrix, 
                         index=self.stops_data['stop_id'], 
                         columns=self.stops_data['stop_id'])
        df.to_csv(self.data_dir / "time_matrix.csv")
        logger.info("Created sample time matrix")


def main():
    """Test the data loader functionality."""
    loader = DataLoader()
    
    # Load all data
    buses = loader.load_buses_data()
    stops = loader.load_stops_data()
    time_matrix = loader.load_time_matrix()
    
    print("Buses Data:")
    print(buses.head())
    print(f"\nStops Data:")
    print(stops.head())
    print(f"\nTime Matrix Shape: {time_matrix.shape}")
    
    # Get problem data
    problem_data = loader.get_problem_data()
    print(f"\nProblem Summary:")
    print(f"Number of buses: {problem_data['num_buses']}")
    print(f"Number of stops: {problem_data['num_stops']}")
    print(f"Total students: {sum(stop['student_count'] for stop in problem_data['stops'])}")
    print(f"Total bus capacity: {sum(bus['capacity'] for bus in problem_data['buses'])}")


if __name__ == "__main__":
    main()