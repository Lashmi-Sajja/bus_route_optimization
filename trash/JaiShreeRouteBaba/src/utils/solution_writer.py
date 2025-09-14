import json
import os
from datetime import datetime
from typing import Dict, Any

from ..models.models import Solution
from ..config import Config


class SolutionWriter:
    """Utility to serialize Solution objects to JSON files"""
    
    def __init__(self, output_dir: str = Config.OUTPUT_DIR):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def save_solution(self, solution: Solution, filename: str = None) -> str:
        """Save solution to JSON file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"solution_{timestamp}.json"
        
        filepath = os.path.join(self.output_dir, filename)
        
        solution_data = self._solution_to_dict(solution)
        
        with open(filepath, 'w') as f:
            json.dump(solution_data, f, indent=2)
        
        return filepath
    
    def _solution_to_dict(self, solution: Solution) -> Dict[str, Any]:
        """Convert Solution object to dictionary"""
        return {
            "metadata": {
                "timestamp": datetime.now().isoformat(),
                "total_buses_used": solution.total_buses_used,
                "total_distance_km": round(solution.total_distance, 2)
            },
            "routes": [
                {
                    "bus_id": route.bus_id,
                    "total_distance_km": round(route.total_distance, 2),
                    "total_demand": route.total_demand,
                    "stops": [
                        {
                            "id": stop.id,
                            "name": stop.name,
                            "demand": stop.demand,
                            "latitude": stop.latitude,
                            "longitude": stop.longitude
                        }
                        for stop in route.stops
                    ]
                }
                for route in solution.routes
            ]
        }
