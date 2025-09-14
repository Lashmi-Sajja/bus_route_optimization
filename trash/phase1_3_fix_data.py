import pandas as pd
import json
import numpy as np
from itertools import combinations

class VRPDataFixer:
    def __init__(self):
        print("PHASE 1.3: FIXING DATA ISSUES")
        print("=" * 40)
        
        # Load datasets
        self.students_df = pd.read_csv('data_foundation/student_data.csv')
        self.edges_df = pd.read_csv('data_foundation/filtered_edge_costs.csv')
        self.stops_students_df = pd.read_csv('route_stops_with_students.csv')
        
        with open('data_foundation/vrp_routes.json', 'r') as f:
            self.current_routes = json.load(f)
    
    def fix_missing_edges(self):
        print("\n1. FIXING MISSING EDGES:")
        
        # Get all unique locations
        all_locations = set()
        for route in self.current_routes:
            all_locations.update(route['locations'])
        all_locations = list(all_locations)
        
        print(f"   Total locations: {len(all_locations)}")
        
        # Create complete edge matrix
        complete_edges = []
        existing_edges = set()
        
        # Add existing edges
        for _, edge in self.edges_df.iterrows():
            key1 = (edge['node1_name'], edge['node2_name'])
            key2 = (edge['node2_name'], edge['node1_name'])
            existing_edges.add(key1)
            existing_edges.add(key2)
            complete_edges.append(edge.to_dict())
        
        # Add missing edges with default values
        missing_count = 0
        for loc1, loc2 in combinations(all_locations, 2):
            if (loc1, loc2) not in existing_edges:
                # Default: 2km, 8 minutes
                complete_edges.append({
                    'node1_id': len(complete_edges) + 1,
                    'node2_id': len(complete_edges) + 2,
                    'node1_name': loc1,
                    'node2_name': loc2,
                    'distance_km': 2.0,
                    'travel_time_minutes': 8.0
                })
                missing_count += 1
        
        self.complete_edges_df = pd.DataFrame(complete_edges)
        print(f"   Added {missing_count} missing edges with default values")
        print(f"   Total edges now: {len(self.complete_edges_df)}")
        
        return self.complete_edges_df
    
    def create_distance_matrix(self):
        print("\n2. CREATING DISTANCE/TIME MATRICES:")
        
        # Get all unique locations
        all_locations = set()
        for route in self.current_routes:
            all_locations.update(route['locations'])
        self.locations = sorted(list(all_locations))
        
        n = len(self.locations)
        self.time_matrix = np.zeros((n, n))
        self.distance_matrix = np.zeros((n, n))
        
        # Create location to index mapping
        self.loc_to_idx = {loc: i for i, loc in enumerate(self.locations)}
        
        # Fill matrices
        for _, edge in self.complete_edges_df.iterrows():
            loc1, loc2 = edge['node1_name'], edge['node2_name']
            if loc1 in self.loc_to_idx and loc2 in self.loc_to_idx:
                i, j = self.loc_to_idx[loc1], self.loc_to_idx[loc2]
                time = edge['travel_time_minutes']
                dist = edge['distance_km']
                
                self.time_matrix[i][j] = time
                self.time_matrix[j][i] = time
                self.distance_matrix[i][j] = dist
                self.distance_matrix[j][i] = dist
        
        print(f"   Created {n}x{n} time and distance matrices")
        return self.time_matrix, self.distance_matrix
    
    def fix_student_mappings(self):
        print("\n3. FIXING STUDENT MAPPINGS:")
        
        # Create clean student demand per location
        student_demand = {}
        
        for _, student in self.students_df.iterrows():
            halt = student['halt']
            # Find best matching location
            best_match = None
            for loc in self.locations:
                if halt.upper() in loc.upper() or loc.upper() in halt.upper():
                    best_match = loc
                    break
            
            if best_match:
                student_demand[best_match] = student_demand.get(best_match, 0) + 1
            else:
                # Use exact match or create new location
                student_demand[halt] = student_demand.get(halt, 0) + 1
        
        # Create demand array aligned with location indices
        self.demand = np.zeros(len(self.locations))
        for i, loc in enumerate(self.locations):
            self.demand[i] = student_demand.get(loc, 0)
        
        total_mapped = int(self.demand.sum())
        print(f"   Mapped {total_mapped}/588 students to locations")
        print(f"   Locations with students: {(self.demand > 0).sum()}")
        
        return self.demand
    
    def create_vrp_data_structure(self):
        print("\n4. CREATING VRP DATA STRUCTURE:")
        
        # Find depot index (College Campus)
        depot_names = ['COLLEGE CAMPUS', 'College Campus', 'COLLEGE', 'Campus']
        depot_idx = 0
        for name in depot_names:
            if name in self.loc_to_idx:
                depot_idx = self.loc_to_idx[name]
                break
        
        # VRP data structure for OR-Tools
        self.vrp_data = {
            'time_matrix': self.time_matrix.astype(int).tolist(),
            'distance_matrix': self.distance_matrix.tolist(),
            'demands': self.demand.astype(int).tolist(),
            'vehicle_capacities': [50] * 15,  # 15 buses, 50 capacity each
            'num_vehicles': 15,
            'depot': depot_idx,
            'locations': self.locations,
            'max_route_time': 90 * 60,  # 90 minutes in seconds
            'service_time': 60  # 1 minute per stop in seconds
        }
        
        print(f"   Depot location: {self.locations[depot_idx]} (index {depot_idx})")
        print(f"   Total locations: {len(self.locations)}")
        print(f"   Total demand: {sum(self.vrp_data['demands'])} students")
        print(f"   Fleet size: {self.vrp_data['num_vehicles']} buses")
        
        return self.vrp_data
    
    def save_processed_data(self):
        print("\n5. SAVING PROCESSED DATA:")
        
        # Save complete edges
        self.complete_edges_df.to_csv('vrp_complete_edges.csv', index=False)
        
        # Save VRP data structure
        with open('vrp_data_structure.json', 'w') as f:
            json.dump(self.vrp_data, f, indent=2)
        
        # Save matrices
        np.save('time_matrix.npy', self.time_matrix)
        np.save('distance_matrix.npy', self.distance_matrix)
        np.save('demand_array.npy', self.demand)
        
        # Save location mapping
        location_df = pd.DataFrame({
            'index': range(len(self.locations)),
            'location_name': self.locations,
            'demand': self.demand
        })
        location_df.to_csv('vrp_locations.csv', index=False)
        
        print(f"   ✅ Saved vrp_complete_edges.csv ({len(self.complete_edges_df)} edges)")
        print(f"   ✅ Saved vrp_data_structure.json")
        print(f"   ✅ Saved matrices and location mapping")
        
        return True
    
    def run_fixes(self):
        print("Starting data fixes...")
        
        # Fix all issues
        self.fix_missing_edges()
        self.create_distance_matrix()
        self.fix_student_mappings()
        self.create_vrp_data_structure()
        self.save_processed_data()
        
        print("\n" + "="*50)
        print("DATA FIXES COMPLETED!")
        print("="*50)
        print("✅ All missing edges filled with default values")
        print("✅ Complete time/distance matrices created")
        print("✅ Student mappings cleaned and aligned")
        print("✅ VRP data structure ready for OR-Tools")
        print("\nREADY FOR PHASE 2: ALGORITHM IMPLEMENTATION")
        
        return self.vrp_data

# Run the fixes
fixer = VRPDataFixer()
vrp_data = fixer.run_fixes()
