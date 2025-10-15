"""Geographic route optimizer with terminus-based sectors and no stop overlap"""
import numpy as np

class GeographicRouteOptimizer:
    def __init__(self, data):
        self.data = data
        self.TARGET_TIME = 85  # Target 85 minutes (5-minute buffer)
        
        # Load actual bus capacities
        self.bus_capacities = self._load_bus_capacities()
        
        # Define terminus points for each route
        self.terminus_points = {
            1: "upperpally pillar no 172",
            2: "sangareddy", 
            3: "KUSHAY GUDA CHARLLA PALLI X ROAD",
            4: "LANGAR HOUSE",
            5: "KUSHAY GUDA BUS DEPOT",
            6: "SAGAR X ROAD",
            7: "ODF(starting)",
            8: "Lakdawala",
            9: "MEHADIPATNAM",
            10: "UPPAL depot",
            11: "GANESH NAGAR (CHINTAL)",
            12: "MALKAJGIRI",
            13: "REHMATH NAGAR",
            14: "DARGA",
            15: "BHEL Metro enclave(Beeramguda)"
        }
        
        print(f"   Loaded {len(self.bus_capacities)} bus capacities")
        print(f"   Configured {len(self.terminus_points)} terminus points")
        
    def _load_bus_capacities(self):
        """Load actual bus capacities"""
        try:
            capacities = []
            with open('routeCapacityDistribution', 'r') as f:
                for line in f:
                    if line.startswith("Route:") and "Capacity:" in line:
                        capacity = int(line.split("Capacity:")[1].strip())
                        capacities.append(capacity)
            return capacities if len(capacities) == 15 else [50] * 15
        except:
            return [50] * 15
    
    def solve(self):
        """Create geographic routes with no stop overlap"""
        print("🔄 Geographic Route Optimizer - Terminus-Based Sectors")
        print("   Creating non-overlapping geographic routes...")
        
        # Find terminus coordinates
        terminus_coords = self._find_terminus_coordinates()
        
        # Create geographic sectors
        sectors = self._create_geographic_sectors(terminus_coords)
        
        # Assign stops to sectors (no overlap)
        route_assignments = self._assign_stops_to_routes(sectors)
        
        # Create optimized routes
        routes = self._create_optimized_routes(route_assignments, terminus_coords)
        
        return self._format_solution(routes)
    
    def _find_terminus_coordinates(self):
        """Find coordinates for terminus points"""
        terminus_coords = {}
        
        for route_num, terminus_name in self.terminus_points.items():
            # Find terminus in stops list (fuzzy matching)
            best_match_idx = None
            best_score = 0
            
            for i, stop_name in enumerate(self.data['stops']):
                # Calculate similarity score
                terminus_clean = terminus_name.upper().replace(' ', '').replace('(', '').replace(')', '')
                stop_clean = stop_name.upper().replace(' ', '').replace('(', '').replace(')', '')
                
                # Check for substring matches
                if terminus_clean in stop_clean or stop_clean in terminus_clean:
                    score = min(len(terminus_clean), len(stop_clean)) / max(len(terminus_clean), len(stop_clean))
                    if score > best_score:
                        best_score = score
                        best_match_idx = i
                
                # Check word matches
                terminus_words = set(terminus_name.upper().split())
                stop_words = set(stop_name.upper().split())
                common_words = terminus_words.intersection(stop_words)
                if common_words:
                    score = len(common_words) / max(len(terminus_words), len(stop_words))
                    if score > best_score:
                        best_score = score
                        best_match_idx = i
            
            if best_match_idx is not None:
                terminus_coords[route_num] = {
                    'index': best_match_idx,
                    'name': self.data['stops'][best_match_idx],
                    'coord': self.data['coordinates'][best_match_idx]
                }
                print(f"   Route {route_num}: {terminus_name} → {self.data['stops'][best_match_idx]}")
            else:
                # Use a distant point if not found
                depot_coord = self.data['coordinates'][self.data['depot']]
                terminus_coords[route_num] = {
                    'index': -1,
                    'name': terminus_name,
                    'coord': (depot_coord[0] + 0.1, depot_coord[1] + 0.1)
                }
                print(f"   Route {route_num}: {terminus_name} → NOT FOUND (using estimated)")
        
        return terminus_coords
    
    def _create_geographic_sectors(self, terminus_coords):
        """Create 15 geographic sectors based on terminus directions"""
        depot_coord = self.data['coordinates'][self.data['depot']]
        sectors = {}
        
        for route_num in range(1, 16):
            if route_num in terminus_coords:
                terminus_coord = terminus_coords[route_num]['coord']
                
                # Calculate direction vector from depot to terminus
                direction = (
                    terminus_coord[0] - depot_coord[0],
                    terminus_coord[1] - depot_coord[1]
                )
                
                sectors[route_num] = {
                    'terminus': terminus_coords[route_num],
                    'direction': direction,
                    'stops': []
                }
        
        return sectors
    
    def _assign_stops_to_routes(self, sectors):
        """Assign each stop to route with closest terminus (distance-based + geographic constraints)"""
        depot_coord = self.data['coordinates'][self.data['depot']]
        unassigned_stops = list(range(len(self.data['stops'])))
        unassigned_stops.remove(self.data['depot'])  # Remove depot
        
        # Remove terminus stops from unassigned (they're endpoints)
        for route_num, sector in sectors.items():
            if sector['terminus']['index'] != -1:
                if sector['terminus']['index'] in unassigned_stops:
                    unassigned_stops.remove(sector['terminus']['index'])
        
        print(f"   Assigning {len(unassigned_stops)} stops using distance-based allocation with geographic constraints...")
        
        # Assign each stop to the route with closest terminus (with constraints)
        for stop_idx in unassigned_stops:
            stop_coord = self.data['coordinates'][stop_idx]
            
            # Find route with closest terminus that meets geographic constraints
            best_route = 1
            shortest_distance = float('inf')
            
            for route_num, sector in sectors.items():
                terminus_coord = sector['terminus']['coord']
                
                # Calculate distance from stop to this terminus
                distance_to_terminus = self._calculate_distance_km(stop_coord, terminus_coord)
                
                # Geographic constraint: stop should be reasonably close to terminus
                if distance_to_terminus > 25:  # Max 25km from terminus
                    continue
                
                # Additional constraint: stop should be on path from depot to terminus
                distance_depot_to_stop = self._calculate_distance_km(depot_coord, stop_coord)
                distance_depot_to_terminus = self._calculate_distance_km(depot_coord, terminus_coord)
                
                # Stop should not be significantly farther from depot than terminus
                if distance_depot_to_stop > distance_depot_to_terminus + 10:  # 10km tolerance
                    continue
                
                if distance_to_terminus < shortest_distance:
                    shortest_distance = distance_to_terminus
                    best_route = route_num
            
            # If no route meets constraints, assign to closest terminus anyway
            if shortest_distance == float('inf'):
                for route_num, sector in sectors.items():
                    terminus_coord = sector['terminus']['coord']
                    distance = self._calculate_distance_km(stop_coord, terminus_coord)
                    if distance < shortest_distance:
                        shortest_distance = distance
                        best_route = route_num
            
            # Assign stop to best route
            sectors[best_route]['stops'].append(stop_idx)
        
        # Print assignment summary
        for route_num, sector in sectors.items():
            total_students = sum(self.data['demands'][idx] for idx in sector['stops'])
            print(f"   Route {route_num}: {len(sector['stops'])} stops, {total_students} students → {sector['terminus']['name']}")
        
        return sectors
    
    def _create_optimized_routes(self, route_assignments, terminus_coords):
        """Create optimized one-way routes using TSP for proper depot→terminus paths"""
        routes = []
        depot_coord = self.data['coordinates'][self.data['depot']]
        
        for route_num in range(1, 16):
            if route_num not in route_assignments:
                continue
                
            sector = route_assignments[route_num]
            bus_capacity = self.bus_capacities[route_num - 1]
            terminus_coord = terminus_coords[route_num]['coord']
            
            print(f"   Optimizing Route {route_num}: {len(sector['stops'])} stops, capacity {bus_capacity}")
            
            if not sector['stops']:
                continue
            
            # Create TSP-optimized path from depot to terminus
            optimized_path = self._solve_depot_to_terminus_tsp(
                sector['stops'], depot_coord, terminus_coord, bus_capacity
            )
            
            if optimized_path:
                routes.append({
                    'route_num': route_num,
                    'stops': optimized_path['stops'],
                    'total_time_minutes': optimized_path['time'],
                    'total_students': optimized_path['students'],
                    'bus_capacity': bus_capacity
                })
        
        return routes
    
    def _solve_depot_to_terminus_tsp(self, stop_indices, depot_coord, terminus_coord, capacity):
        """Solve TSP for optimal depot→stops→terminus path"""
        if not stop_indices:
            return None
        
        # Use nearest neighbor heuristic for depot→terminus path
        path = self._nearest_neighbor_depot_to_terminus(stop_indices, depot_coord, terminus_coord, capacity)
        
        return path
    
    def _nearest_neighbor_depot_to_terminus(self, stop_indices, depot_coord, terminus_coord, capacity):
        """Nearest neighbor heuristic optimized for depot→terminus flow"""
        
        # Start from depot
        current_coord = depot_coord
        unvisited = stop_indices.copy()
        route_stops = [{'stop': self.data['stops'][self.data['depot']], 'students': 0}]
        total_distance = 0
        total_students = 0
        
        # Build path using nearest neighbor with terminus bias
        while unvisited and total_students < capacity:
            best_stop = None
            best_score = float('inf')
            
            for stop_idx in unvisited:
                stop_coord = self.data['coordinates'][stop_idx]
                
                # Distance from current position to stop
                dist_to_stop = self._calculate_distance_km(current_coord, stop_coord)
                
                # Distance from stop to terminus (progress measure)
                dist_stop_to_terminus = self._calculate_distance_km(stop_coord, terminus_coord)
                
                # Combined score: favor stops that are close AND make progress toward terminus
                score = dist_to_stop + 0.3 * dist_stop_to_terminus
                
                # Check capacity constraint
                students_at_stop = self.data['demands'][stop_idx]
                
                if total_students + students_at_stop <= capacity and score < best_score:
                    best_score = score
                    best_stop = stop_idx
            
            if best_stop is None:
                break
                
            # Add stop to path
            unvisited.remove(best_stop)
            stop_coord = self.data['coordinates'][best_stop]
            total_distance += self._calculate_distance_km(current_coord, stop_coord)
            
            # Add students
            students_at_stop = min(
                self.data['demands'][best_stop],
                capacity - total_students
            )
            
            if students_at_stop > 0:
                route_stops.append({
                    'stop': self.data['stops'][best_stop],
                    'students': students_at_stop
                })
                total_students += students_at_stop
            
            current_coord = stop_coord
        
        # Add final distance to terminus
        total_distance += self._calculate_distance_km(current_coord, terminus_coord)
        
        return {
            'stops': route_stops,
            'time': total_distance * 1.5,  # Convert km to minutes
            'students': total_students
        }
    
    def _calculate_distance_km(self, coord1, coord2):
        """Calculate distance between coordinates in km"""
        lat1, lon1 = coord1
        lat2, lon2 = coord2
        
        # Haversine formula
        lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
        c = 2 * np.arcsin(np.sqrt(a))
        
        return c * 6371  # Earth radius in km
    
    def _format_solution(self, routes):
        """Format solution with geographic routes"""
        formatted_routes = []
        total_time = 0
        total_students = 0
        
        for route in routes:
            route_num = route['route_num']
            time_minutes = route['total_time_minutes']
            students = route['total_students']
            capacity = route['bus_capacity']
            
            formatted_routes.append({
                'bus_id': f'Route_{route_num}',
                'stops': route['stops'],
                'total_time_minutes': float(time_minutes),
                'students_served': int(students),
                'capacity_utilization': float(students / capacity),
                'bus_capacity': int(capacity),
                'exceeds_90_min': bool(time_minutes > 90),
                'terminus': self.terminus_points[route_num]
            })
            
            total_time += time_minutes
            total_students += students
        
        routes_within_limit = sum(1 for r in formatted_routes if not r['exceeds_90_min'])
        
        print(f"   Total students assigned: {total_students}/588")
        print(f"   Routes within 90min: {routes_within_limit}/{len(formatted_routes)}")
        
        return {
            'routes': formatted_routes,
            'summary': {
                'total_buses_used': len(formatted_routes),
                'total_time_minutes': float(total_time),
                'total_students_served': int(total_students),
                'average_capacity_utilization': float(np.mean([r['capacity_utilization'] for r in formatted_routes]) if formatted_routes else 0),
                'routes_within_90min': int(routes_within_limit),
                'routes_exceeding_90min': int(len(formatted_routes) - routes_within_limit),
                'constraint_compliance': bool(routes_within_limit == len(formatted_routes))
            }
        }
