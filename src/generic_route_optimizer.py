from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class GenericRouteOptimizer:
    """
    Generic route optimizer implementing depot-to-terminus logic.
    Routes start at college campus and end at terminus points (no return to depot).
    """
    
    def __init__(self, students_data: List[Dict], fleet_config: Dict):
        self.students_data = students_data
        self.fleet_config = fleet_config
        self.pickup_locations = self._extract_pickup_locations()
        self.depot_index = 0  # College campus is always index 0
        
    def _extract_pickup_locations(self) -> List[str]:
        """Extract unique pickup locations from student data"""
        locations = set()
        for student in self.students_data:
            locations.add(student['pickup_location'])
        return ['College Campus'] + sorted(list(locations))
    
    def _create_travel_matrix(self) -> np.ndarray:
        """Create travel time matrix between all locations"""
        n_locations = len(self.pickup_locations)
        # Simplified matrix - in real implementation, use geocoding + routing APIs
        matrix = np.random.randint(10, 60, size=(n_locations, n_locations))
        np.fill_diagonal(matrix, 0)
        return matrix
    
    def _calculate_demands(self) -> List[int]:
        """Calculate student demand at each pickup location"""
        location_counts = {}
        for student in self.students_data:
            loc = student['pickup_location']
            location_counts[loc] = location_counts.get(loc, 0) + 1
        
        demands = [0]  # Depot has 0 demand
        for location in self.pickup_locations[1:]:  # Skip depot
            demands.append(location_counts.get(location, 0))
        return demands
    
    def _identify_terminus_points(self) -> Dict[int, int]:
        """Identify terminus points for each route based on geographic clustering"""
        # Simplified: use furthest points as terminus
        # In real implementation, use geographic clustering
        n_buses = self.fleet_config.get('total_buses', 3)
        n_locations = len(self.pickup_locations)
        
        terminus_mapping = {}
        for bus_idx in range(n_buses):
            # Assign terminus as furthest pickup location for each bus
            terminus_idx = (bus_idx % (n_locations - 1)) + 1
            terminus_mapping[bus_idx] = terminus_idx
            
        return terminus_mapping
    
    def optimize_routes(self) -> Optional[Dict]:
        """Optimize routes using depot-to-terminus logic"""
        logger.info("Starting generic route optimization with terminus logic...")
        
        # Prepare data
        travel_matrix = self._create_travel_matrix()
        demands = self._calculate_demands()
        terminus_mapping = self._identify_terminus_points()
        
        n_locations = len(self.pickup_locations)
        n_buses = self.fleet_config.get('total_buses', 3)
        bus_capacity = self.fleet_config.get('bus_capacity', 50)
        
        # Simple greedy assignment for demonstration
        routes = []
        students_assigned = 0
        
        for bus_idx in range(n_buses):
            route = {
                'bus_id': f'Bus_{bus_idx + 1:03d}',
                'route_sequence': [],
                'total_time': 0,
                'total_students': 0,
                'terminus': self.pickup_locations[terminus_mapping[bus_idx]]
            }
            
            # Add depot
            route['route_sequence'].append({
                'stop_name': 'College Campus',
                'stop_index': 0,
                'students_pickup': 0,
                'is_depot': True,
                'is_terminus': False
            })
            
            # Add pickup locations with students
            remaining_capacity = bus_capacity
            for i, location in enumerate(self.pickup_locations[1:], 1):
                students_at_location = sum(1 for s in self.students_data if s['pickup_location'] == location)
                
                if students_at_location > 0 and remaining_capacity >= students_at_location:
                    route['route_sequence'].append({
                        'stop_name': location,
                        'stop_index': i,
                        'students_pickup': students_at_location,
                        'is_depot': False,
                        'is_terminus': location == route['terminus']
                    })
                    route['total_students'] += students_at_location
                    remaining_capacity -= students_at_location
                    students_assigned += students_at_location
            
            # Calculate route time (simplified)
            route['total_time'] = len(route['route_sequence']) * 15  # 15 min per stop
            routes.append(route)
            
            if students_assigned >= len(self.students_data):
                break
        
        return {
            'routes': routes,
            'total_time': sum(r['total_time'] for r in routes),
            'total_buses_used': len([r for r in routes if r['total_students'] > 0]),
            'pickup_locations': self.pickup_locations,
            'optimization_type': 'depot_to_terminus'
        }
    
    def _format_solution(self, manager, routing, solution, travel_matrix, terminus_mapping) -> Dict:
        """Format the optimization solution"""
        routes = []
        total_time = 0
        
        for bus_idx in range(routing.vehicles()):
            route = {
                'bus_id': f'Bus_{bus_idx + 1:03d}',
                'route_sequence': [],
                'total_time': 0,
                'total_students': 0,
                'terminus': self.pickup_locations[terminus_mapping[bus_idx]]
            }
            
            index = routing.Start(bus_idx)
            route_time = 0
            
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                location = self.pickup_locations[node_index]
                
                # Calculate students at this stop
                students_count = 0
                if node_index > 0:  # Not depot
                    for student in self.students_data:
                        if student['pickup_location'] == location:
                            students_count += 1
                
                route['route_sequence'].append({
                    'stop_name': location,
                    'stop_index': node_index,
                    'students_pickup': students_count,
                    'is_depot': node_index == 0,
                    'is_terminus': False
                })
                
                route['total_students'] += students_count
                
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                
                if not routing.IsEnd(index):
                    route_time += travel_matrix[manager.IndexToNode(previous_index)][manager.IndexToNode(index)]
            
            # Mark terminus
            if route['route_sequence']:
                route['route_sequence'][-1]['is_terminus'] = True
            
            route['total_time'] = route_time
            total_time += route_time
            routes.append(route)
        
        return {
            'routes': routes,
            'total_time': total_time,
            'total_buses_used': len([r for r in routes if r['route_sequence']]),
            'pickup_locations': self.pickup_locations,
            'optimization_type': 'depot_to_terminus'
        }
