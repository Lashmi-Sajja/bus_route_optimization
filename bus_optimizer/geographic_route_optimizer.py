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
        """Assign each stop to exactly one route (no overlap)"""
        depot_coord = self.data['coordinates'][self.data['depot']]
        unassigned_stops = list(range(len(self.data['stops'])))
        unassigned_stops.remove(self.data['depot'])  # Remove depot
        
        # Remove terminus stops from unassigned (they're endpoints)
        for route_num, sector in sectors.items():
            if sector['terminus']['index'] != -1:
                if sector['terminus']['index'] in unassigned_stops:
                    unassigned_stops.remove(sector['terminus']['index'])
        
        print(f"   Assigning {len(unassigned_stops)} stops to 15 routes...")
        
        # Assign each stop to the route with closest terminus direction
        for stop_idx in unassigned_stops:
            stop_coord = self.data['coordinates'][stop_idx]
            
            # Calculate direction from depot to this stop
            stop_direction = (
                stop_coord[0] - depot_coord[0],
                stop_coord[1] - depot_coord[1]
            )
            
            # Find route with most similar direction
            best_route = 1
            best_similarity = -2  # Cosine similarity ranges from -1 to 1
            
            for route_num, sector in sectors.items():
                terminus_direction = sector['direction']
                
                # Calculate cosine similarity
                dot_product = (stop_direction[0] * terminus_direction[0] + 
                             stop_direction[1] * terminus_direction[1])
                
                stop_magnitude = np.sqrt(stop_direction[0]**2 + stop_direction[1]**2)
                terminus_magnitude = np.sqrt(terminus_direction[0]**2 + terminus_direction[1]**2)
                
                if stop_magnitude > 0 and terminus_magnitude > 0:
                    similarity = dot_product / (stop_magnitude * terminus_magnitude)
                    
                    if similarity > best_similarity:
                        best_similarity = similarity
                        best_route = route_num
            
            # Assign stop to best route
            sectors[best_route]['stops'].append(stop_idx)
        
        # Print assignment summary
        for route_num, sector in sectors.items():
            print(f"   Route {route_num}: {len(sector['stops'])} stops → {sector['terminus']['name']}")
        
        return sectors
    
    def _create_optimized_routes(self, route_assignments, terminus_coords):
        """Create optimized one-way routes from depot to terminus"""
        routes = []
        depot_coord = self.data['coordinates'][self.data['depot']]
        
        for route_num in range(1, 16):
            if route_num not in route_assignments:
                continue
                
            sector = route_assignments[route_num]
            bus_capacity = self.bus_capacities[route_num - 1]
            
            print(f"   Optimizing Route {route_num}: {len(sector['stops'])} stops, capacity {bus_capacity}")
            
            # Start with depot
            route_stops = [
                {'stop': self.data['stops'][self.data['depot']], 'students': 0}
            ]
            
            # Sort stops by distance from depot (for logical progression)
            stops_with_distance = []
            for stop_idx in sector['stops']:
                coord = self.data['coordinates'][stop_idx]
                distance = self._calculate_distance_km(depot_coord, coord)
                stops_with_distance.append((stop_idx, distance))
            
            stops_with_distance.sort(key=lambda x: x[1])  # Sort by distance
            
            # Add stops in order
            total_students = 0
            total_time = 0
            last_coord = depot_coord
            
            for stop_idx, _ in stops_with_distance:
                if total_students >= bus_capacity:
                    break
                    
                stop_coord = self.data['coordinates'][stop_idx]
                distance_km = self._calculate_distance_km(last_coord, stop_coord)
                
                # Check time constraint
                if total_time + (distance_km * 1.5) > self.TARGET_TIME:
                    break
                
                students = min(
                    self.data['demands'][stop_idx],
                    bus_capacity - total_students
                )
                
                if students > 0:
                    route_stops.append({
                        'stop': self.data['stops'][stop_idx],
                        'students': students
                    })
                    
                    total_students += students
                    total_time += distance_km * 1.5
                    last_coord = stop_coord
            
            # Add terminus as final stop
            terminus_info = terminus_coords[route_num]
            if terminus_info['index'] != -1:
                terminus_distance = self._calculate_distance_km(last_coord, terminus_info['coord'])
                total_time += terminus_distance * 1.5
                
                route_stops.append({
                    'stop': terminus_info['name'],
                    'students': 0  # Terminus has no pickup
                })
            
            if len(route_stops) > 1:  # Must have at least depot + one stop
                routes.append({
                    'route_num': route_num,
                    'stops': route_stops,
                    'total_time_minutes': total_time,
                    'total_students': total_students,
                    'bus_capacity': bus_capacity
                })
        
        return routes
    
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
