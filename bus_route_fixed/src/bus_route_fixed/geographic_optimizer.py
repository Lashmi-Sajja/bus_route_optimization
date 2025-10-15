"""Geographic optimizer for directionally coherent routes"""
import numpy as np
from typing import Dict, List, Tuple, Set
from sklearn.cluster import KMeans
from geopy.distance import geodesic

class GeographicOptimizer:
    def __init__(self, depot_coords: Tuple[float, float]):
        self.depot_coords = depot_coords
    
    def cluster_stops_geographically(self, 
                                   stop_coords: Dict[str, Tuple[float, float]], 
                                   n_clusters: int = 15) -> Dict[int, List[str]]:
        """Cluster stops by geographic proximity"""
        if not stop_coords:
            return {}
        
        # Remove depot from clustering
        stops = [stop for stop in stop_coords.keys() if stop != "COLLEGE CAMPUS"]
        coords = [stop_coords[stop] for stop in stops]
        
        if len(stops) <= n_clusters:
            # If fewer stops than clusters, each stop gets its own cluster
            return {i: [stops[i]] for i in range(len(stops))}
        
        # Perform K-means clustering
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(coords)
        
        # Group stops by cluster
        clusters = {}
        for i, stop in enumerate(stops):
            cluster_id = cluster_labels[i]
            if cluster_id not in clusters:
                clusters[cluster_id] = []
            clusters[cluster_id].append(stop)
        
        return clusters
    
    def optimize_route_sequence(self, 
                              stops: List[str], 
                              stop_coords: Dict[str, Tuple[float, float]],
                              travel_times: Dict[Tuple[str, str], float]) -> List[str]:
        """Optimize sequence within a cluster for minimum travel time"""
        if len(stops) <= 1:
            return stops
        
        # Start from depot
        current_stop = "COLLEGE CAMPUS"
        remaining_stops = set(stops)
        route = []
        
        while remaining_stops:
            # Find nearest unvisited stop
            nearest_stop = None
            min_time = float('inf')
            
            for stop in remaining_stops:
                travel_key = (current_stop, stop)
                if travel_key in travel_times:
                    time = travel_times[travel_key]
                else:
                    # Fallback to geographic distance
                    time = self._calculate_travel_time(
                        stop_coords.get(current_stop, self.depot_coords),
                        stop_coords.get(stop, (0, 0))
                    )
                
                if time < min_time:
                    min_time = time
                    nearest_stop = stop
            
            if nearest_stop:
                route.append(nearest_stop)
                remaining_stops.remove(nearest_stop)
                current_stop = nearest_stop
        
        return route
    
    def ensure_directional_coherence(self, 
                                   route: List[str], 
                                   stop_coords: Dict[str, Tuple[float, float]]) -> List[str]:
        """Ensure route follows coherent directional movement"""
        if len(route) <= 2:
            return route
        
        # Calculate direction from depot to first stop
        depot_coord = stop_coords.get("COLLEGE CAMPUS", self.depot_coords)
        first_stop_coord = stop_coords.get(route[0], (0, 0))
        
        # Sort remaining stops by distance from depot (radial pattern)
        def distance_from_depot(stop):
            coord = stop_coords.get(stop, (0, 0))
            return geodesic(depot_coord, coord).kilometers
        
        # Keep first stop, sort rest by distance
        if len(route) > 1:
            first_stop = route[0]
            remaining = sorted(route[1:], key=distance_from_depot)
            return [first_stop] + remaining
        
        return route
    
    def _calculate_travel_time(self, coord1: Tuple[float, float], coord2: Tuple[float, float]) -> float:
        """Calculate estimated travel time between coordinates"""
        distance_km = geodesic(coord1, coord2).kilometers
        # Assume average speed of 30 km/h in city traffic
        return distance_km / 30 * 60  # Convert to minutes
    
    def get_route_terminus_time(self, 
                              route: List[str], 
                              travel_times: Dict[Tuple[str, str], float],
                              stop_coords: Dict[str, Tuple[float, float]]) -> float:
        """Calculate total time from depot to terminus"""
        if not route:
            return 0
        
        total_time = 0
        current_stop = "COLLEGE CAMPUS"
        
        for next_stop in route:
            travel_key = (current_stop, next_stop)
            if travel_key in travel_times:
                total_time += travel_times[travel_key]
            else:
                # Fallback calculation
                total_time += self._calculate_travel_time(
                    stop_coords.get(current_stop, self.depot_coords),
                    stop_coords.get(next_stop, (0, 0))
                )
            current_stop = next_stop
        
        return total_time
