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
        
        # Handle different fleet config formats
        if 'bus_capacities' in fleet_config:
            self.bus_capacities = fleet_config['bus_capacities']
        else:
            capacity = fleet_config.get('bus_capacity', 50)
            self.bus_capacities = [capacity] * fleet_config['total_buses']
        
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
        n_buses = len(self.bus_capacities)
        
        # Simple greedy assignment for demonstration
        routes = []
        students_assigned = 0
        unassigned_students = list(self.students_data)
        
        for bus_idx in range(n_buses):
            bus_capacity = self.bus_capacities[bus_idx]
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
            students_on_this_bus = []
            
            for i, location in enumerate(self.pickup_locations[1:], 1):
                # Find students at this location who haven't been assigned
                students_at_location = [s for s in unassigned_students if s['pickup_location'] == location]
                students_to_assign = min(len(students_at_location), remaining_capacity)
                
                if students_to_assign > 0:
                    route['route_sequence'].append({
                        'stop_name': location,
                        'stop_index': i,
                        'students_pickup': students_to_assign,
                        'is_depot': False,
                        'is_terminus': location == route['terminus']
                    })
                    
                    # Assign students to this bus
                    assigned_students = students_at_location[:students_to_assign]
                    students_on_this_bus.extend(assigned_students)
                    for student in assigned_students:
                        unassigned_students.remove(student)
                    
                    route['total_students'] += students_to_assign
                    remaining_capacity -= students_to_assign
                    students_assigned += students_to_assign
                    
                    if remaining_capacity == 0:
                        break
            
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
    
    def _generate_reports(self, solution: Dict, output_dir: str):
        """Generate CSV reports similar to Happy Ride system"""
        import pandas as pd
        import json
        import os
        
        # Student assignments report - use actual assignment logic
        assignments = []
        unassigned_students = list(self.students_data)
        
        for i, route in enumerate(solution['routes']):
            if route['route_sequence']:
                bus_capacity = self.bus_capacities[i]
                remaining_capacity = bus_capacity
                
                # Assign students based on route stops
                for stop in route['route_sequence']:
                    if not stop['is_depot'] and stop['students_pickup'] > 0:
                        # Find students at this location who haven't been assigned
                        students_at_location = [s for s in unassigned_students if s['pickup_location'] == stop['stop_name']]
                        students_to_assign = min(len(students_at_location), stop['students_pickup'], remaining_capacity)
                        
                        # Assign these students to this bus
                        for j in range(students_to_assign):
                            student = students_at_location[j]
                            assignments.append({
                                'student_id': student['student_id'],
                                'student_name': student['student_name'],
                                'pickup_location': student['pickup_location'],
                                'bus_id': route['bus_id'],
                                'route_number': i + 1
                            })
                            unassigned_students.remove(student)
                            remaining_capacity -= 1
        
        # Save student assignments CSV
        df_assignments = pd.DataFrame(assignments)
        df_assignments.to_csv(os.path.join(output_dir, 'reports', 'student_assignments.csv'), index=False)
        
        # Route summary report
        route_summary = []
        for i, route in enumerate(solution['routes']):
            if route['route_sequence']:
                bus_capacity = self.bus_capacities[i]
                route_summary.append({
                    'route_number': i + 1,
                    'bus_id': route['bus_id'],
                    'total_students': route['total_students'],
                    'total_stops': len(route['route_sequence']),
                    'terminus': route['terminus'],
                    'bus_capacity': bus_capacity,
                    'capacity_utilization': f"{(route['total_students']/bus_capacity)*100:.1f}%"
                })
        
        df_summary = pd.DataFrame(route_summary)
        df_summary.to_csv(os.path.join(output_dir, 'reports', 'route_summary.csv'), index=False)
        
        # Detailed JSON report
        with open(os.path.join(output_dir, 'reports', 'optimized_routes.json'), 'w') as f:
            json.dump(solution, f, indent=2)
    
    def _generate_route_maps(self, solution: Dict, output_dir: str):
        """Generate route visualization maps"""
        import matplotlib.pyplot as plt
        import matplotlib.patches as patches
        import os
        
        for i, route in enumerate(solution['routes']):
            if route['route_sequence']:
                fig, ax = plt.subplots(figsize=(12, 8))
                
                # Create tube map style visualization
                stops = [stop['stop_name'] for stop in route['route_sequence']]
                y_pos = 0.5
                x_positions = [i * 2 for i in range(len(stops))]
                
                # Draw route line
                ax.plot(x_positions, [y_pos] * len(stops), 'b-', linewidth=4, alpha=0.7)
                
                # Draw stops
                for j, (x, stop) in enumerate(zip(x_positions, stops)):
                    # Stop circle
                    circle = patches.Circle((x, y_pos), 0.2, facecolor='white', edgecolor='blue', linewidth=2)
                    ax.add_patch(circle)
                    
                    # Stop name
                    ax.text(x, y_pos - 0.5, stop, ha='center', va='top', fontsize=10, weight='bold')
                    
                    # Student count
                    student_count = sum(1 for s in self.students_data if s['pickup_location'] == stop)
                    if student_count > 0:
                        ax.text(x, y_pos + 0.3, f'{student_count} students', ha='center', va='bottom', fontsize=8)
                
                # Styling
                ax.set_xlim(-1, max(x_positions) + 1)
                ax.set_ylim(-1, 1.5)
                ax.set_aspect('equal')
                ax.axis('off')
                
                # Title
                plt.title(f'Route {i+1} - {route["bus_id"]}\nTerminus: {route["terminus"]} | Students: {route["total_students"]}', 
                         fontsize=14, weight='bold', pad=20)
                
                # Save map
                plt.tight_layout()
                plt.savefig(os.path.join(output_dir, 'route_maps', f'route_{i+1}_map.png'), 
                           dpi=300, bbox_inches='tight')
                plt.close()
