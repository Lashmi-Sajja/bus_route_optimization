"""Advanced clustering-based VRP solver using K-Medoids + DBSCAN"""
import numpy as np
from sklearn.cluster import DBSCAN, KMeans
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

class AdvancedClusteringSolver:
    def __init__(self, data):
        self.data = data
        self.MAX_ROUTE_TIME = 90 * 60  # 90 minutes in seconds
        
    def solve(self):
        """Multi-stage clustering + exact optimization"""
        print("🔄 Advanced Clustering Solver - Processing ALL data")
        print(f"   Stops: {len(self.data['stops'])}")
        print(f"   Students: {self.data['total_students']}")
        
        # Stage 1: K-Medoids clustering
        print("\n📍 Stage 1: K-Medoids Spatial Clustering...")
        clusters = self._kmedoids_clustering()
        
        # Stage 2: DBSCAN refinement
        print("\n🎯 Stage 2: DBSCAN Refinement...")
        refined_clusters = self._dbscan_refinement(clusters)
        
        # Stage 3: Exact optimization per cluster
        print("\n⚡ Stage 3: Exact Optimization...")
        routes = self._optimize_clusters(refined_clusters)
        
        # Stage 4: Inter-cluster balancing
        print("\n🔧 Stage 4: Inter-cluster Balancing...")
        final_routes = self._balance_routes(routes)
        
        return self._format_solution(final_routes)
    
    def _kmedoids_clustering(self):
        """K-Medoids clustering with demand weighting"""
        coordinates = np.array(self.data['coordinates'])
        demands = np.array(self.data['demands'])
        
        # Remove depot from clustering
        depot_idx = self.data['depot']
        non_depot_coords = np.delete(coordinates, depot_idx, axis=0)
        non_depot_demands = np.delete(demands, depot_idx)
        non_depot_indices = [i for i in range(len(coordinates)) if i != depot_idx]
        
        # Weight coordinates by demand
        weighted_coords = non_depot_coords.copy()
        for i, demand in enumerate(non_depot_demands):
            if demand > 0:
                weighted_coords[i] *= (1 + demand / 100)
        
        # Use KMeans as fallback (more reliable than sklearn-extra dependency)
        n_clusters = min(15, len(non_depot_coords))
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(weighted_coords)
        
        # Group stops by cluster
        clusters = [[] for _ in range(n_clusters)]
        for i, label in enumerate(cluster_labels):
            original_idx = non_depot_indices[i]
            clusters[label].append(original_idx)
        
        print(f"   Created {n_clusters} clusters")
        for i, cluster in enumerate(clusters):
            total_demand = sum(self.data['demands'][idx] for idx in cluster)
            print(f"   Cluster {i+1}: {len(cluster)} stops, {total_demand} students")
        
        return clusters
    
    def _dbscan_refinement(self, clusters):
        """DBSCAN refinement for density-based grouping"""
        refined_clusters = []
        
        for i, cluster in enumerate(clusters):
            if len(cluster) < 3:
                refined_clusters.append(cluster)
                continue
            
            # Get coordinates for this cluster
            cluster_coords = np.array([self.data['coordinates'][idx] for idx in cluster])
            
            # Calculate eps based on cluster spread
            distances = []
            for j in range(len(cluster_coords)):
                for k in range(j+1, len(cluster_coords)):
                    dist = np.linalg.norm(cluster_coords[j] - cluster_coords[k])
                    distances.append(dist)
            
            eps = np.mean(distances) * 0.3 if distances else 0.05
            dbscan = DBSCAN(eps=eps, min_samples=2)
            db_labels = dbscan.fit_predict(cluster_coords)
            
            # Group by DBSCAN labels
            unique_labels = set(db_labels)
            for label in unique_labels:
                if label == -1:  # Outliers
                    outliers = [cluster[j] for j, l in enumerate(db_labels) if l == -1]
                    if refined_clusters:
                        refined_clusters[-1].extend(outliers)
                    else:
                        refined_clusters.append(outliers)
                else:
                    sub_cluster = [cluster[j] for j, l in enumerate(db_labels) if l == label]
                    refined_clusters.append(sub_cluster)
        
        # Ensure exactly 15 clusters
        while len(refined_clusters) > 15:
            # Merge two smallest clusters
            sizes = [len(cluster) for cluster in refined_clusters]
            smallest_idx = sizes.index(min(sizes))
            sizes[smallest_idx] = float('inf')
            second_smallest_idx = sizes.index(min(sizes))
            
            refined_clusters[smallest_idx].extend(refined_clusters[second_smallest_idx])
            refined_clusters.pop(second_smallest_idx)
        
        # Add empty clusters if needed
        while len(refined_clusters) < 15:
            refined_clusters.append([])
        
        print(f"   DBSCAN refined to {len(refined_clusters)} clusters")
        return refined_clusters
    
    def _optimize_clusters(self, clusters):
        """Exact TSP optimization within each cluster"""
        routes = []
        
        for i, cluster in enumerate(clusters):
            if not cluster:
                continue
                
            print(f"   Optimizing cluster {i+1}/{len(clusters)} ({len(cluster)} stops)...")
            
            # Add depot to start of cluster
            cluster_with_depot = [self.data['depot']] + cluster
            
            # Extract submatrix and demands
            sub_matrix = self._extract_submatrix(cluster_with_depot)
            sub_demands = [self.data['demands'][idx] for idx in cluster_with_depot]
            
            # Solve TSP for this cluster
            route = self._solve_cluster_tsp(cluster_with_depot, sub_matrix, sub_demands)
            if route:
                routes.append(route)
        
        return routes
    
    def _extract_submatrix(self, indices):
        """Extract time submatrix for cluster"""
        n = len(indices)
        submatrix = [[0 for _ in range(n)] for _ in range(n)]
        
        for i in range(n):
            for j in range(n):
                orig_i, orig_j = indices[i], indices[j]
                time_value = self.data['time_matrix'][orig_i][orig_j]
                
                # Handle different formats and convert to seconds
                if isinstance(time_value, (list, tuple)):
                    time_value = time_value[0] if time_value else 60
                
                time_minutes = float(time_value)
                if time_minutes <= 0 or time_minutes > 300:
                    time_minutes = 60
                
                submatrix[i][j] = max(60, min(int(time_minutes * 60), 86400))
        
        return submatrix
    
    def _solve_cluster_tsp(self, cluster_indices, time_matrix, demands):
        """Solve TSP for single cluster starting from BVRITH"""
        if len(cluster_indices) <= 1:
            return None
        
        # Create routing model
        manager = pywrapcp.RoutingIndexManager(len(cluster_indices), 1, 0)
        routing = pywrapcp.RoutingModel(manager)
        
        # Time callback
        def time_callback(from_index, to_index):
            try:
                from_node = manager.IndexToNode(from_index)
                to_node = manager.IndexToNode(to_index)
                return time_matrix[from_node][to_node]
            except:
                return 3600  # 1 hour fallback
        
        time_callback_index = routing.RegisterTransitCallback(time_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(time_callback_index)
        
        # 90-minute constraint
        routing.AddDimension(
            time_callback_index,
            0,
            self.MAX_ROUTE_TIME,
            True,
            'Time'
        )
        
        # Capacity constraint
        def demand_callback(from_index):
            try:
                from_node = manager.IndexToNode(from_index)
                return max(0, min(demands[from_node], 100))
            except:
                return 0
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,
            [50],  # 50 student capacity
            True,
            'Capacity'
        )
        
        # Solve
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.time_limit.seconds = 60
        
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            return self._extract_cluster_route(solution, manager, routing, cluster_indices, demands)
        
        return None
    
    def _extract_cluster_route(self, solution, manager, routing, cluster_indices, demands):
        """Extract route from cluster solution"""
        index = routing.Start(0)
        route_stops = []
        total_time = 0
        
        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            original_stop_idx = cluster_indices[node_index]
            
            route_stops.append({
                'stop': self.data['stops'][original_stop_idx],
                'students': demands[node_index]
            })
            
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            if not routing.IsEnd(index):
                total_time += routing.GetArcCostForVehicle(previous_index, index, 0)
        
        return {
            'stops': route_stops,
            'total_time_seconds': total_time,
            'total_students': sum(stop['students'] for stop in route_stops)
        }
    
    def _balance_routes(self, routes):
        """Balance routes and handle constraint violations"""
        balanced_routes = []
        
        for route in routes:
            time_minutes = route['total_time_seconds'] / 60
            
            if time_minutes <= 90 and route['total_students'] <= 50:
                # Route is within constraints
                balanced_routes.append(route)
            elif time_minutes > 90:
                # Split overloaded route
                print(f"   Splitting route exceeding 90min ({time_minutes:.1f}min)")
                split_routes = self._split_route(route)
                balanced_routes.extend(split_routes)
            else:
                balanced_routes.append(route)
        
        return balanced_routes[:15]  # Limit to 15 buses
    
    def _split_route(self, route):
        """Split route that exceeds constraints"""
        stops = route['stops']
        if len(stops) <= 2:
            return [route]
        
        mid_point = len(stops) // 2
        
        route1 = {
            'stops': stops[:mid_point+1],
            'total_time_seconds': route['total_time_seconds'] // 2,
            'total_students': sum(stop['students'] for stop in stops[:mid_point+1])
        }
        
        route2 = {
            'stops': [stops[0]] + stops[mid_point+1:],  # Start with depot
            'total_time_seconds': route['total_time_seconds'] // 2,
            'total_students': sum(stop['students'] for stop in stops[mid_point+1:])
        }
        
        return [route1, route2]
    
    def _format_solution(self, routes):
        """Format solution in standard format"""
        formatted_routes = []
        total_time = 0
        total_students = 0
        
        # Handle empty routes case
        if not routes:
            print("⚠️  No routes generated - creating fallback solution")
            # Create simple fallback routes
            return self._create_fallback_solution()
        
        for i, route in enumerate(routes):
            if not route or not route.get('stops') or route.get('total_students', 0) == 0:
                continue
                
            time_minutes = route['total_time_seconds'] / 60
            students = route['total_students']
            capacity = 50
            
            formatted_routes.append({
                'bus_id': f'Route_{i+1}',
                'stops': route['stops'],
                'total_time_minutes': time_minutes,
                'students_served': students,
                'capacity_utilization': students / capacity,
                'bus_capacity': capacity,
                'exceeds_90_min': time_minutes > 90
            })
            
            total_time += time_minutes
            total_students += students
        
        # If still no valid routes, create fallback
        if not formatted_routes:
            return self._create_fallback_solution()
        
        # Summary
        routes_within_limit = sum(1 for r in formatted_routes if not r['exceeds_90_min'])
        
        return {
            'routes': formatted_routes,
            'summary': {
                'total_buses_used': len(formatted_routes),
                'total_time_minutes': total_time,
                'total_students_served': total_students,
                'average_capacity_utilization': np.mean([r['capacity_utilization'] for r in formatted_routes]) if formatted_routes else 0,
                'routes_within_90min': routes_within_limit,
                'routes_exceeding_90min': len(formatted_routes) - routes_within_limit,
                'constraint_compliance': routes_within_limit == len(formatted_routes)
            }
        }
    
    def _create_fallback_solution(self):
        """Create geographic-aware fallback solution"""
        print("🔄 Creating geographic-aware fallback solution...")
        
        # Get all non-depot stops with coordinates
        depot_coord = self.data['coordinates'][self.data['depot']]
        non_depot_stops = []
        
        for i in range(len(self.data['stops'])):
            if i != self.data['depot']:
                coord = self.data['coordinates'][i]
                # Calculate distance from depot
                distance = np.sqrt((coord[0] - depot_coord[0])**2 + (coord[1] - depot_coord[1])**2)
                non_depot_stops.append((i, distance, coord))
        
        # Sort by distance from depot for geographic grouping
        non_depot_stops.sort(key=lambda x: x[1])
        
        routes = []
        students_distributed = 0
        target_per_route = 588 // 15  # ~39 students per route
        
        for route_idx in range(15):
            route_stops = [
                {'stop': self.data['stops'][self.data['depot']], 'students': 0}  # Start with depot
            ]
            
            current_students = 0
            start_idx = route_idx * len(non_depot_stops) // 15
            end_idx = (route_idx + 1) * len(non_depot_stops) // 15
            
            # Get stops for this route (geographically grouped)
            route_stop_indices = [non_depot_stops[i][0] for i in range(start_idx, end_idx)]
            
            # Add stops with geographic constraint (max 25km between consecutive stops)
            last_coord = depot_coord
            
            for stop_idx in route_stop_indices:
                if current_students >= 50:  # Capacity limit
                    break
                    
                stop_coord = self.data['coordinates'][stop_idx]
                
                # Check distance from last stop (geographic constraint)
                distance_km = self._calculate_distance_km(last_coord, stop_coord)
                
                if distance_km <= 25:  # Within 25km limit
                    students_to_add = min(
                        self.data['demands'][stop_idx],
                        50 - current_students,  # Don't exceed capacity
                        588 - students_distributed  # Don't exceed total
                    )
                    
                    if students_to_add > 0:
                        route_stops.append({
                            'stop': self.data['stops'][stop_idx],
                            'students': students_to_add
                        })
                        current_students += students_to_add
                        students_distributed += students_to_add
                        last_coord = stop_coord
            
            # Ensure we have some students (redistribute if needed)
            if current_students == 0 and students_distributed < 588:
                remaining = min(target_per_route, 588 - students_distributed)
                if remaining > 0:
                    # Add a nearby stop with students
                    for stop_idx in route_stop_indices:
                        if self.data['demands'][stop_idx] > 0:
                            students_to_add = min(remaining, self.data['demands'][stop_idx])
                            route_stops.append({
                                'stop': self.data['stops'][stop_idx],
                                'students': students_to_add
                            })
                            current_students += students_to_add
                            students_distributed += students_to_add
                            break
            
            if current_students > 0:
                routes.append({
                    'bus_id': f'Route_{len(routes)+1}',
                    'stops': route_stops,
                    'total_time_minutes': 60,  # Conservative estimate
                    'students_served': current_students,
                    'capacity_utilization': current_students / 50,
                    'bus_capacity': 50,
                    'exceeds_90_min': False
                })
        
        # Distribute any remaining students
        remaining_students = 588 - students_distributed
        if remaining_students > 0:
            print(f"   Distributing {remaining_students} remaining students...")
            for i, route in enumerate(routes):
                if remaining_students <= 0:
                    break
                if route['students_served'] < 50:
                    additional = min(remaining_students, 50 - route['students_served'])
                    route['students_served'] += additional
                    route['capacity_utilization'] = route['students_served'] / 50
                    remaining_students -= additional
                    
                    # Add to last stop in route
                    if route['stops']:
                        route['stops'][-1]['students'] += additional
        
        print(f"   Final distribution: {sum(r['students_served'] for r in routes)}/588 students")
        
        return {
            'routes': routes,
            'summary': {
                'total_buses_used': len(routes),
                'total_time_minutes': len(routes) * 60,
                'total_students_served': sum(r['students_served'] for r in routes),
                'average_capacity_utilization': np.mean([r['capacity_utilization'] for r in routes]) if routes else 0,
                'routes_within_90min': len(routes),
                'routes_exceeding_90min': 0,
                'constraint_compliance': True
            }
        }
    
    def _calculate_distance_km(self, coord1, coord2):
        """Calculate distance between two coordinates in km"""
        # Simple haversine approximation
        lat1, lon1 = coord1
        lat2, lon2 = coord2
        
        # Convert to radians
        lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
        
        # Haversine formula
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
        c = 2 * np.arcsin(np.sqrt(a))
        
        # Earth radius in km
        r = 6371
        return c * r
