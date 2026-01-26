import numpy as np
from typing import List

class TimeMatrixGenerator:
    """
    Generates travel time matrix for bus route optimization.
    Currently uses fallback estimation method until OSRM coordinates are available.
    """
    
    def generate_time_matrix(self, stops: List[str]) -> np.ndarray:
        """
        Generate travel time matrix for given stops.
        
        Args:
            stops: List of stop names including COLLEGE CAMPUS
            
        Returns:
            numpy array of travel times in minutes
        """
        n = len(stops)
        matrix = np.zeros((n, n), dtype=int)
        
        # Create stop-to-index mapping
        stop_to_idx = {stop: idx for idx, stop in enumerate(stops)}
        
        # Set base travel times (fallback method until OSRM integration)
        for i in range(n):
            for j in range(n):
                if i == j:
                    matrix[i][j] = 0
                else:
                    # Estimate: 5 minutes base + 2 minutes per stop difference
                    matrix[i][j] = abs(i - j) * 2 + 5
        
        # Special handling for college campus (typically longer distances)
        college_idx = stop_to_idx.get("COLLEGE CAMPUS")
        if college_idx is not None:
            for i in range(n):
                if i != college_idx:
                    # College is typically 15-30 minutes from most stops
                    matrix[i][college_idx] = min(30, max(15, abs(i - college_idx) * 3 + 10))
                    matrix[college_idx][i] = matrix[i][college_idx]
        
        return matrix
