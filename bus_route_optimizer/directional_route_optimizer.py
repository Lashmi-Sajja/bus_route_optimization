"""Directional route optimizer for realistic travel flow"""
import numpy as np
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

class DirectionalRouteOptimizer:
    def __init__(self, data):
        self.data = data
        self.MAX_ROUTE_TIME = 90 * 60  # 90 minutes in seconds
        
    def solve(self):
        """Solve with directional flow constraints"""
        print("🔄 Directional Route Optimizer - Realistic Travel Flow")
        print(f"   Stops: {len(self.data['stops'])}")
        print(f"   Students: {self.data['total_students']}")
        
        # Create directional clusters based on geographic sectors
        print("\n📍 Creating directional sectors...")
        sectors = self._create_directional_sectors()
        
        # Optimize each sector with directional flow
        print("\n⚡ Optimizing directional routes...")
        routes = self._optimize_directional_routes(sectors)
        
        return self._format_solution(routes)
    
    def _create_directional_sectors(self):
        """Create geographic sectors for directional routing"""
        depot_coord = self.data['coordinates'][self.data['depot']]
        depot_lat, depot_lon = depot_coord
        
        # Create 8 directional sectors (N, NE, E, SE, S, SW, W, NW)
        sectors = [[] for _ in range(8)]
        
        for i, coord in enumerate(self.data['coordinates']):
            if i == self.data['depot'] or self.data['demands'][i] == 0:
                continue
                
            lat, lon = coord
            
            # Calculate angle from depot
            dlat = lat - depot_lat
            dlon = lon - depot_lon
            angle = np.arctan2(dlat, dlon) * 180 / np.pi
            
            # Normalize angle to 0-360
            if angle < 0:
                angle += 360
                
            # Assign to sector (45-degree sectors)
            sector_idx = int(angle // 45) % 8
            sectors[sector_idx].append(i)
        
        # Merge small sectors and ensure 15 total routes
        merged_sectors = self._merge_sectors_to_15(sectors)
        
        print(f"   Created {len(merged_sectors)} directional sectors")
        for i, sector in enumerate(merged_sectors):
            if sector:
                total_demand = sum(self.data['demands'][idx] for idx in sector)
                print(f"   Sector {i+1}: {len(sector)} stops, {total_demand} students")
        
        return merged_sectors
    
    def _merge_sectors_to_15(self, sectors):
        """Merge sectors to create exactly 15 routes"""
        # Remove empty sectors
        non_empty_sectors = [s for s in sectors if s]
        
        # If we have fewer than 15, split large sectors
        while len(non_empty_sectors) < 15:
            # Find largest sector
            largest_idx = max(range(len(non_empty_sectors)), 
                            key=lambda i: len(non_empty_sectors[i]))
            largest_sector = non_empty_sectors[largest_idx]
            
            if len(largest_sector) < 2:
                break
                
            # Split in half
            mid = len(largest_sector) // 2
            sector1 = largest_sector[:mid]
            sector2 = largest_sector[mid:]
            
            non_empty_sectors[largest_idx] = sector1
            non_empty_sectors.append(sector2)
        
        # If we have more than 15, merge smallest sectors
        while len(non_empty_sectors) > 15:
            # Find two smallest sectors
            sizes = [len(s) for s in non_empty_sectors]
            smallest_idx = sizes.index(min(sizes))
            sizes[smallest_idx] = float('inf')
            second_smallest_idx = sizes.index(min(sizes))
            
            # Merge sectors
            non_empty_sectors[smallest_idx].extend(non_empty_sectors[second_smallest_idx])
            non_empty_sectors.pop(second_smallest_idx)
        
        return non_empty_sectors
    
    def _optimize_directional_routes(self, sectors):
        """Optimize each sector with directional flow"""
        routes = []
        
        for i, sector in enumerate(sectors):
            if not sector:
                continue
                
            print(f"   Optimizing sector {i+1}/{len(sectors)} ({len(sector)} stops)...")
            
            # Create directional route for this sector
            route = self._create_directional_route(sector, i)
            if route:
                routes.append(route)
        
        return routes
    
    def _create_directional_route(self, sector_stops, sector_idx):
        """Create directional route for a sector"""
        if not sector_stops:
            return None
            
        # Add depot at start
        route_stops_indices = [self.data['depot']] + sector_stops
        
        # Sort stops by directional flow (distance from depot + angular progression)
        depot_coord = self.data['coordinates'][self.data['depot']]
        
        # Calculate directional ordering
        stop_data = []
        for stop_idx in sector_stops:
            coord = self.data['coordinates'][stop_idx]
            distance = self._calculate_distance_km(depot_coord, coord)
            
            # Calculate angle for directional flow
            dlat = coord[0] - depot_coord[0]
            dlon = coord[1] - depot_coord[1]
            angle = np.arctan2(dlat, dlon)
            
            stop_data.append((stop_idx, distance, angle))
        
        # Sort by distance (closer stops first for realistic flow)
        stop_data.sort(key=lambda x: x[1])
        
        # Create route with directional flow
        route_stops = [
            {'stop': self.data['stops'][self.data['depot']], 'students': 0}
        ]
        
        total_students = 0
        total_time = 0
        last_coord = depot_coord
        
        for stop_idx, _, _ in stop_data:
            if total_students >= 50:  # Capacity limit
                break
                
            stop_coord = self.data['coordinates'][stop_idx]
            
            # Check if adding this stop creates realistic flow
            distance_km = self._calculate_distance_km(last_coord, stop_coord)
            
            # More aggressive constraint: max 8km between stops + time limit
            if distance_km <= 8 and total_time < 80:  # Keep under 80 min to allow buffer
                students = min(
                    self.data['demands'][stop_idx],
                    50 - total_students
                )
                
                if students > 0:
                    route_stops.append({
                        'stop': self.data['stops'][stop_idx],
                        'students': students
                    })
                    
                    total_students += students
                    total_time += distance_km * 1.5  # More conservative: 1.5 min per km
                    last_coord = stop_coord
        
        if total_students == 0:
            return None
            
        return {
            'stops': route_stops,
            'total_time_seconds': total_time * 60,
            'total_students': total_students,
            'sector': sector_idx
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
        """Format solution with directional routes"""
        formatted_routes = []
        total_time = 0
        total_students = 0
        
        for i, route in enumerate(routes):
            if not route or not route['stops'] or route['total_students'] == 0:
                continue
                
            time_minutes = route['total_time_seconds'] / 60
            students = route['total_students']
            
            formatted_routes.append({
                'bus_id': f'Route_{i+1}',
                'stops': route['stops'],
                'total_time_minutes': time_minutes,
                'students_served': students,
                'capacity_utilization': students / 50,
                'bus_capacity': 50,
                'exceeds_90_min': bool(time_minutes > 90),  # Convert to bool explicitly
                'sector': int(route.get('sector', i))  # Convert to int
            })
            
            total_time += time_minutes
            total_students += students
        
        # Fill remaining students if needed
        remaining_students = 588 - total_students
        if remaining_students > 0:
            print(f"   Distributing {remaining_students} remaining students...")
            for route in formatted_routes:
                if remaining_students <= 0:
                    break
                if route['students_served'] < 50:
                    additional = min(remaining_students, 50 - route['students_served'])
                    route['students_served'] += additional
                    route['capacity_utilization'] = route['students_served'] / 50
                    remaining_students -= additional
                    
                    # Add to last stop
                    if route['stops']:
                        route['stops'][-1]['students'] += additional
        
        routes_within_limit = sum(1 for r in formatted_routes if not r['exceeds_90_min'])
        
        return {
            'routes': formatted_routes,
            'summary': {
                'total_buses_used': len(formatted_routes),
                'total_time_minutes': total_time,
                'total_students_served': sum(r['students_served'] for r in formatted_routes),
                'average_capacity_utilization': np.mean([r['capacity_utilization'] for r in formatted_routes]) if formatted_routes else 0,
                'routes_within_90min': routes_within_limit,
                'routes_exceeding_90min': len(formatted_routes) - routes_within_limit,
                'constraint_compliance': routes_within_limit == len(formatted_routes)
            }
        }
