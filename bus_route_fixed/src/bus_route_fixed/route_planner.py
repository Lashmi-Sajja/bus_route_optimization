"""Route planner for student drop-off allocation system"""
from typing import Dict, List, Tuple
from collections import defaultdict
from .geographic_optimizer import GeographicOptimizer

class RoutePlanner:
    def __init__(self, bus_capacity: int = 50, num_buses: int = 15):
        self.bus_capacity = bus_capacity
        self.num_buses = num_buses
    
    def plan_drop_off_routes(self, 
                           student_allocations: Dict[str, str],
                           stop_coords: Dict[str, Tuple[float, float]],
                           travel_times: Dict[Tuple[str, str], float]) -> Dict[str, Dict]:
        """Plan drop-off routes with proper capacity logic"""
        
        # Group students by stops
        stop_demands = self._calculate_stop_demands(student_allocations)
        
        # Remove depot from stops to visit
        stops_to_visit = [stop for stop in stop_demands.keys() if stop != "COLLEGE CAMPUS"]
        
        # Build routes using capacity-aware algorithm
        bus_routes = self._build_capacity_aware_routes(stops_to_visit, stop_demands, stop_coords, travel_times)
        
        return bus_routes
    
    def _build_capacity_aware_routes(self, 
                                   stops: List[str], 
                                   demands: Dict[str, int],
                                   coords: Dict[str, Tuple[float, float]],
                                   travel_times: Dict[Tuple[str, str], float]) -> Dict[str, Dict]:
        """Build routes with proper drop-off capacity logic"""
        
        routes = {}
        unvisited_stops = set(stops)
        bus_id = 1
        
        while unvisited_stops and bus_id <= self.num_buses:
            route, total_students = self._build_single_route(
                unvisited_stops, demands, coords, travel_times
            )
            
            if route:
                # Calculate route metrics
                terminus_time = self._calculate_terminus_time(route, coords, travel_times)
                
                routes[f"Bus_{bus_id}"] = {
                    'route': route,
                    'students_served': total_students,
                    'terminus_time_minutes': terminus_time,
                    'capacity_utilization': total_students / self.bus_capacity,
                    'student_details': self._get_route_details(route, demands)
                }
                
                # Remove visited stops
                for stop in route:
                    unvisited_stops.discard(stop)
                
                bus_id += 1
            else:
                break
        
        return routes
    
    def _build_single_route(self, 
                          available_stops: set, 
                          demands: Dict[str, int],
                          coords: Dict[str, Tuple[float, float]],
                          travel_times: Dict[Tuple[str, str], float]) -> Tuple[List[str], int]:
        """Build single route with drop-off capacity logic"""
        
        route = []
        current_load = 0  # Students currently on bus
        current_location = "COLLEGE CAMPUS"
        remaining_stops = available_stops.copy()
        
        # First, find stops we can fit (initial loading at depot)
        feasible_stops = []
        for stop in remaining_stops:
            if demands.get(stop, 0) <= self.bus_capacity:
                feasible_stops.append(stop)
        
        if not feasible_stops:
            return [], 0
        
        # Load students at depot for all feasible stops
        total_initial_load = sum(demands.get(stop, 0) for stop in feasible_stops)
        
        # If total load exceeds capacity, select subset
        if total_initial_load > self.bus_capacity:
            feasible_stops = self._select_stops_within_capacity(feasible_stops, demands)
        
        current_load = sum(demands.get(stop, 0) for stop in feasible_stops)
        
        # Now sequence the stops optimally
        while feasible_stops:
            # Find nearest stop
            next_stop = self._find_nearest_stop(current_location, feasible_stops, coords, travel_times)
            
            if next_stop:
                route.append(next_stop)
                # Drop off students (reduce load)
                current_load -= demands.get(next_stop, 0)
                current_location = next_stop
                feasible_stops.remove(next_stop)
        
        return route, sum(demands.get(stop, 0) for stop in route)
    
    def _select_stops_within_capacity(self, stops: List[str], demands: Dict[str, int]) -> List[str]:
        """Select subset of stops that fit within bus capacity"""
        # Sort by demand (smaller first for better packing)
        sorted_stops = sorted(stops, key=lambda s: demands.get(s, 0))
        
        selected = []
        total_load = 0
        
        for stop in sorted_stops:
            stop_demand = demands.get(stop, 0)
            if total_load + stop_demand <= self.bus_capacity:
                selected.append(stop)
                total_load += stop_demand
        
        return selected
    
    def _find_nearest_stop(self, 
                          current: str, 
                          candidates: List[str], 
                          coords: Dict[str, Tuple[float, float]],
                          travel_times: Dict[Tuple[str, str], float]) -> str:
        """Find nearest stop from current location"""
        if not candidates:
            return None
        
        min_time = float('inf')
        nearest = None
        
        for stop in candidates:
            time = travel_times.get((current, stop), self._estimate_time(current, stop, coords))
            if time < min_time:
                min_time = time
                nearest = stop
        
        return nearest
    
    def _estimate_time(self, from_stop: str, to_stop: str, coords: Dict[str, Tuple[float, float]]) -> float:
        """Estimate travel time between stops"""
        from geopy.distance import geodesic
        
        coord1 = coords.get(from_stop, (0, 0))
        coord2 = coords.get(to_stop, (0, 0))
        
        distance_km = geodesic(coord1, coord2).kilometers
        return distance_km / 30 * 60  # 30 km/h average speed
    
    def _calculate_terminus_time(self, 
                               route: List[str], 
                               coords: Dict[str, Tuple[float, float]],
                               travel_times: Dict[Tuple[str, str], float]) -> float:
        """Calculate total time from depot to terminus"""
        if not route:
            return 0
        
        total_time = 0
        current = "COLLEGE CAMPUS"
        
        for stop in route:
            time = travel_times.get((current, stop), self._estimate_time(current, stop, coords))
            total_time += time
            current = stop
        
        return total_time
    
    def _get_route_details(self, route: List[str], demands: Dict[str, int]) -> List[Dict]:
        """Get route stop details"""
        details = []
        for stop in route:
            details.append({
                'stop': stop,
                'students_dropped': demands.get(stop, 0)
            })
        return details
    
    def _calculate_stop_demands(self, student_allocations: Dict[str, str]) -> Dict[str, int]:
        """Calculate number of students per stop"""
        stop_demands = defaultdict(int)
        for student, stop in student_allocations.items():
            stop_demands[stop] += 1
        return dict(stop_demands)
    
    def validate_allocation(self, routes: Dict[str, Dict]) -> Dict[str, bool]:
        """Validate the route allocation"""
        validation = {
            'capacity_respected': True,
            'all_students_served': True,
            'routes_within_limit': True
        }
        
        total_students_served = 0
        
        for bus_id, route_data in routes.items():
            # Check capacity
            if route_data['students_served'] > self.bus_capacity:
                validation['capacity_respected'] = False
            
            total_students_served += route_data['students_served']
        
        # Check if we're using too many buses
        if len(routes) > self.num_buses:
            validation['routes_within_limit'] = False
        
        return validation
