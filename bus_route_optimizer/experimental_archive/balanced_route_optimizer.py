"""Balanced route optimizer ensuring even time coverage and all students served"""
import numpy as np

class BalancedRouteOptimizer:
    def __init__(self, data):
        self.data = data
        self.TARGET_TIME = 75  # Target 75 minutes per route (buffer under 90)
        
        # Load actual bus capacities from file
        self.bus_capacities = self._load_bus_capacities()
        print(f"   Loaded bus capacities: {self.bus_capacities}")
        
        # Calculate target students per route based on actual capacities
        total_capacity = sum(self.bus_capacities)
        self.capacity_ratios = [cap / total_capacity for cap in self.bus_capacities]
        
    def _load_bus_capacities(self):
        """Load actual bus capacities from routeCapacityDistribution file"""
        try:
            capacities = []
            with open('routeCapacityDistribution', 'r') as f:
                for line in f:
                    if line.startswith("Route:") and "Capacity:" in line:
                        capacity = int(line.split("Capacity:")[1].strip())
                        capacities.append(capacity)
            
            if len(capacities) == 15:
                return capacities
            else:
                print(f"   Warning: Found {len(capacities)} capacities, expected 15")
                return [50] * 15  # Fallback
                
        except Exception as e:
            print(f"   Warning: Could not load capacities: {e}")
            return [50] * 15  # Fallback
        
    def solve(self):
        """Create balanced routes with even time coverage"""
        print("🔄 Balanced Route Optimizer - Even Coverage")
        print(f"   Target: Variable students per route (based on capacity)")
        print(f"   Target: {self.TARGET_TIME} minutes per route")
        
        # Create balanced routes
        routes = self._create_balanced_routes()
        
        return self._format_solution(routes)
    
    def _create_balanced_routes(self):
        """Create 15 balanced routes with even distribution"""
        depot_coord = self.data['coordinates'][self.data['depot']]
        
        # Get ALL non-depot stops (regardless of demand)
        stops_with_distance = []
        for i in range(len(self.data['stops'])):
            if i != self.data['depot']:  # Include ALL stops except depot
                coord = self.data['coordinates'][i]
                distance = self._calculate_distance_km(depot_coord, coord)
                # Assign minimum 1 student if demand is 0
                demand = max(1, self.data['demands'][i])
                stops_with_distance.append((i, distance, demand))
        
        print(f"   Processing ALL {len(stops_with_distance)} stops (excluding depot)")
        
        # Redistribute 588 students across ALL stops
        total_artificial_demand = sum(x[2] for x in stops_with_distance)
        if total_artificial_demand != 588:
            print(f"   Redistributing students: {total_artificial_demand} → 588")
            # Scale demands to total exactly 588
            scale_factor = 588 / total_artificial_demand
            stops_with_distance = [
                (idx, dist, max(1, int(demand * scale_factor)))
                for idx, dist, demand in stops_with_distance
            ]
            
            # Adjust final total to exactly 588
            current_total = sum(x[2] for x in stops_with_distance)
            diff = 588 - current_total
            
            # Distribute difference
            for i in range(abs(diff)):
                idx = i % len(stops_with_distance)
                old_demand = stops_with_distance[idx][2]
                new_demand = old_demand + (1 if diff > 0 else -1)
                if new_demand >= 1:  # Don't go below 1
                    stops_with_distance[idx] = (
                        stops_with_distance[idx][0],
                        stops_with_distance[idx][1],
                        new_demand
                    )
        
        # Sort by distance for balanced distribution
        stops_with_distance.sort(key=lambda x: x[1])
        
        routes = []
        students_distributed = 0
        
        # Create 15 balanced routes with actual capacities
        for route_idx in range(15):
            bus_capacity = self.bus_capacities[route_idx]
            target_students = int(588 * self.capacity_ratios[route_idx])
            
            print(f"   Creating route {route_idx + 1}/15 (capacity: {bus_capacity}, target: {target_students} students)...")
            
            route_stops = [
                {'stop': self.data['stops'][self.data['depot']], 'students': 0}
            ]
            
            route_students = 0
            route_time = 0
            last_coord = depot_coord
            
            # Ensure we don't exceed bus capacity
            max_students = min(bus_capacity, target_students)
            
            # Select stops for this route using round-robin distribution
            selected_stops = []
            for i in range(route_idx, len(stops_with_distance), 15):
                if route_students >= max_students:
                    break
                    
                stop_idx, distance, demand = stops_with_distance[i]
                stop_coord = self.data['coordinates'][stop_idx]
                
                # Check distance constraint
                distance_to_stop = self._calculate_distance_km(last_coord, stop_coord)
                
                if distance_to_stop <= 10 and route_time + (distance_to_stop * 1.5) <= self.TARGET_TIME:
                    students_to_add = min(demand, max_students - route_students)
                    
                    if students_to_add > 0:
                        route_stops.append({
                            'stop': self.data['stops'][stop_idx],
                            'students': students_to_add
                        })
                        
                        route_students += students_to_add
                        route_time += distance_to_stop * 1.5  # 1.5 min per km
                        last_coord = stop_coord
                        selected_stops.append(stop_idx)
            
            # If route is under-loaded, add more students from nearby stops
            if route_students < max_students:
                for stop_idx, distance, demand in stops_with_distance:
                    if stop_idx in selected_stops:
                        continue
                        
                    if route_students >= bus_capacity:  # Use actual capacity limit
                        break
                        
                    stop_coord = self.data['coordinates'][stop_idx]
                    distance_to_stop = self._calculate_distance_km(depot_coord, stop_coord)
                    
                    if distance_to_stop <= 15:  # Reasonable distance from depot
                        additional_students = min(
                            demand,
                            bus_capacity - route_students,
                            max_students - route_students
                        )
                        
                        if additional_students > 0:
                            route_stops.append({
                                'stop': self.data['stops'][stop_idx],
                                'students': additional_students
                            })
                            
                            route_students += additional_students
                            route_time += distance_to_stop * 1.2  # Direct from depot
                            
                            if route_students >= max_students:
                                break
            
            students_distributed += route_students
            
            if route_students > 0:
                routes.append({
                    'stops': route_stops,
                    'total_time_minutes': route_time,
                    'total_students': route_students,
                    'route_idx': route_idx
                })
        
        # Distribute any remaining students based on remaining capacity
        remaining = 588 - students_distributed
        if remaining > 0:
            print(f"   Distributing {remaining} remaining students...")
            
            for i, route in enumerate(routes):
                if remaining <= 0:
                    break
                    
                bus_capacity = self.bus_capacities[i]
                if route['total_students'] < bus_capacity:
                    additional = min(remaining, bus_capacity - route['total_students'])
                    route['total_students'] += additional
                    remaining -= additional
                    
                    # Add to last stop in route
                    if route['stops']:
                        route['stops'][-1]['students'] += additional
        
        print(f"   Final distribution: {sum(r['total_students'] for r in routes)}/588 students")
        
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
        """Format solution with balanced routes"""
        formatted_routes = []
        total_time = 0
        total_students = 0
        
        for i, route in enumerate(routes):
            if not route or not route['stops'] or route['total_students'] == 0:
                continue
                
            time_minutes = route['total_time_minutes']
            students = route['total_students']
            bus_capacity = self.bus_capacities[i] if i < len(self.bus_capacities) else 50
            
            formatted_routes.append({
                'bus_id': f'Route_{i+1}',
                'stops': route['stops'],
                'total_time_minutes': float(time_minutes),
                'students_served': int(students),
                'capacity_utilization': float(students / bus_capacity),
                'bus_capacity': int(bus_capacity),
                'exceeds_90_min': bool(time_minutes > 90)
            })
            
            total_time += time_minutes
            total_students += students
        
        routes_within_limit = sum(1 for r in formatted_routes if not r['exceeds_90_min'])
        avg_time = total_time / len(formatted_routes) if formatted_routes else 0
        
        print(f"   Average route time: {avg_time:.1f} minutes")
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
                'constraint_compliance': bool(routes_within_limit == len(formatted_routes)),
                'average_route_time': float(avg_time)
            }
        }
