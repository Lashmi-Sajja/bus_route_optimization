import json
import csv
import math
from typing import List, Dict, Tuple

from ..models.models import Stop, Bus
from ..config import Config


class DataLoader:
    def __init__(self, foundation_dir: str = Config.FOUNDATION_DIR):
        self.foundation_dir = foundation_dir
    
    def _load_coordinates(self) -> Dict[str, Tuple[float, float]]:
        """Load coordinates from CSV file"""
        coords = {}
        with open(f"{self.foundation_dir}/location_with_cords.csv", 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = row['name'].strip()
                coords[name] = (float(row['latitude']), float(row['longitude']))
                # Also store normalized version for fuzzy matching
                coords[name.upper()] = (float(row['latitude']), float(row['longitude']))
        return coords
    
    def _find_coordinates(self, location_name: str, coords: Dict[str, Tuple[float, float]]) -> Tuple[float, float]:
        """Find coordinates with fuzzy matching"""
        # Direct match
        if location_name in coords:
            return coords[location_name]
        
        # Case insensitive match
        upper_name = location_name.upper()
        if upper_name in coords:
            return coords[upper_name]
        
        # Partial match
        for coord_name in coords:
            if location_name.upper() in coord_name.upper() or coord_name.upper() in location_name.upper():
                return coords[coord_name]
        
        # Default to Hyderabad center if no match found
        print(f"Warning: No coordinates found for '{location_name}', using default location")
        return (17.3850, 78.4867)  # Hyderabad center
    
    def _haversine_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points using Haversine formula"""
        R = 6371  # Earth's radius in km
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
        return R * 2 * math.asin(math.sqrt(a))

    def load_stops(self) -> List[Stop]:
        """Load stops from foundation data.json with coordinates from CSV"""
        try:
            with open(f"{self.foundation_dir}/data.json", 'r') as f:
                data = json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Foundation data file not found: {self.foundation_dir}/data.json")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in data file: {e}")
        
        coords = self._load_coordinates()
        stops = []
        
        for i, location in enumerate(data["locations"]):
            if i == data["depot_index"]:
                continue
                
            name = location["name"]
            lat, lon = self._find_coordinates(name, coords)
            
            stop = Stop(
                id=i,
                name=name,
                latitude=lat,
                longitude=lon,
                demand=location["demand"]
            )
            stops.append(stop)
        
        return stops
    
    def load_distance_matrix(self) -> List[List[float]]:
        """Calculate distance matrix from CSV coordinates"""
        try:
            with open(f"{self.foundation_dir}/data.json", 'r') as f:
                data = json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Foundation data file not found: {self.foundation_dir}/data.json")
        
        coords = self._load_coordinates()
        locations = data["locations"]
        n = len(locations)
        
        # Build coordinate list in order
        location_coords = []
        for location in locations:
            name = location["name"]
            lat, lon = self._find_coordinates(name, coords)
            location_coords.append((lat, lon))
        
        # Calculate distance matrix
        distance_matrix = []
        for i in range(n):
            row = []
            for j in range(n):
                if i == j:
                    row.append(0.0)
                else:
                    lat1, lon1 = location_coords[i]
                    lat2, lon2 = location_coords[j]
                    distance = self._haversine_distance(lat1, lon1, lat2, lon2)
                    row.append(distance)
            distance_matrix.append(row)
        
        return distance_matrix
    
    def validate_data_consistency(self, stops: List[Stop], distance_matrix: List[List[float]]) -> None:
        """Validate that stops and distance matrix are consistent"""
        # Total locations = stops + depot
        expected_size = len(stops) + 1
        actual_size = len(distance_matrix)
        
        if actual_size != expected_size:
            raise ValueError(f"Distance matrix size ({actual_size}) doesn't match number of locations ({expected_size})")
        
        # Check matrix is square
        for i, row in enumerate(distance_matrix):
            if len(row) != actual_size:
                raise ValueError(f"Distance matrix row {i} has {len(row)} elements, expected {actual_size}")
        
        # Check matrix has reasonable values (0-1000 km for city routing)
        for i, row in enumerate(distance_matrix):
            for j, distance in enumerate(row):
                if distance < 0:
                    raise ValueError(f"Negative distance at matrix[{i}][{j}]: {distance}")
                if distance > 1000:
                    print(f"Warning: Large distance at matrix[{i}][{j}]: {distance}km")
        
        # Check diagonal is zero (distance from location to itself)
        for i in range(actual_size):
            if distance_matrix[i][i] != 0:
                print(f"Warning: Non-zero diagonal at matrix[{i}][{i}]: {distance_matrix[i][i]}")
        
        # Check for invalid demands vs bus capacity
        max_demand = max(stop.demand for stop in stops) if stops else 0
        if max_demand > Config.DEFAULT_BUS_CAPACITY:
            raise ValueError(f"Stop demand ({max_demand}) exceeds bus capacity ({Config.DEFAULT_BUS_CAPACITY})")
        
        print(f"✅ Data validation passed: {len(stops)} stops, {actual_size}x{actual_size} matrix")
    
    def get_depot_location(self) -> Tuple[float, float]:
        """Get depot coordinates from data"""
        try:
            with open(f"{self.foundation_dir}/data.json", 'r') as f:
                data = json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Foundation data file not found: {self.foundation_dir}/data.json")
        
        coords = self._load_coordinates()
        depot_index = data["depot_index"]
        depot_name = data["locations"][depot_index]["name"]
        
        return self._find_coordinates(depot_name, coords)

    def create_fleet(self, num_buses: int = None) -> List[Bus]:
        """Create a fleet of buses"""
        if num_buses is None:
            num_buses = Config.MAX_BUSES
        
        return [
            Bus(id=i, capacity=Config.DEFAULT_BUS_CAPACITY) 
            for i in range(num_buses)
        ]
