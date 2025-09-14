import pandas as pd
import json
import numpy as np

class VRPDataValidator:
    def __init__(self):
        print("PHASE 1.2: DATA VALIDATION & CLEANING")
        print("=" * 40)
        
        # Load all datasets
        self.students_df = pd.read_csv('data_foundation/student_data.csv')
        self.edges_df = pd.read_csv('data_foundation/filtered_edge_costs.csv')
        self.stops_students_df = pd.read_csv('route_stops_with_students.csv')
        self.pairs_df = pd.read_csv('all_route_pairs_complete.csv')
        
        with open('data_foundation/vrp_routes.json', 'r') as f:
            self.current_routes = json.load(f)
    
    def validate_student_data(self):
        print("\n1. STUDENT DATA VALIDATION:")
        print(f"   Total students: {len(self.students_df)}")
        print(f"   Students with routes: {self.students_df['route'].notna().sum()}")
        print(f"   Students with stops: {self.students_df['halt'].notna().sum()}")
        
        # Check for missing data
        missing_route = self.students_df['route'].isna().sum()
        missing_halt = self.students_df['halt'].isna().sum()
        
        if missing_route > 0:
            print(f"   ⚠️  {missing_route} students missing route assignment")
        if missing_halt > 0:
            print(f"   ⚠️  {missing_halt} students missing halt/stop")
        
        return missing_route == 0 and missing_halt == 0
    
    def validate_network_connectivity(self):
        print("\n2. NETWORK CONNECTIVITY:")
        
        # Get all unique locations
        all_locations = set()
        for route in self.current_routes:
            all_locations.update(route['locations'])
        
        # Check edge coverage
        edge_locations = set(self.edges_df['node1_name'].unique()) | set(self.edges_df['node2_name'].unique())
        
        print(f"   Total unique locations: {len(all_locations)}")
        print(f"   Locations with edges: {len(edge_locations)}")
        
        missing_edges = all_locations - edge_locations
        if missing_edges:
            print(f"   ⚠️  {len(missing_edges)} locations missing from edge data")
            print(f"   Missing: {list(missing_edges)[:5]}...")
        
        return len(missing_edges) == 0
    
    def validate_time_constraints(self):
        print("\n3. TIME CONSTRAINT VALIDATION:")
        
        # Check current route times
        route_times = []
        for _, route in enumerate(self.current_routes):
            route_pairs = self.pairs_df[self.pairs_df['route_id'] == route['route_id']]
            total_time = route_pairs['travel_time_minutes'].sum()
            
            # Add service time (1 min per stop)
            service_time = len(route['locations']) * 1
            total_route_time = total_time + service_time
            
            route_times.append({
                'route_id': route['route_id'],
                'travel_time': total_time,
                'service_time': service_time,
                'total_time': total_route_time,
                'exceeds_limit': total_route_time > 90
            })
        
        route_times_df = pd.DataFrame(route_times)
        exceeding_routes = route_times_df['exceeds_limit'].sum()
        
        print(f"   Routes exceeding 90min limit: {exceeding_routes}/{len(route_times_df)}")
        print(f"   Average route time: {route_times_df['total_time'].mean():.1f} minutes")
        print(f"   Max route time: {route_times_df['total_time'].max():.1f} minutes")
        
        return route_times_df
    
    def validate_student_assignments(self):
        print("\n4. STUDENT ASSIGNMENT VALIDATION:")
        
        # Check if all students can be mapped to stops
        student_stops = set(self.students_df['halt'].unique())
        route_stops = set(self.stops_students_df['stop_name'].unique())
        
        mapped_students = self.stops_students_df['student_count'].sum()
        
        print(f"   Total students: {len(self.students_df)}")
        print(f"   Mapped students: {mapped_students}")
        print(f"   Unique student stops: {len(student_stops)}")
        print(f"   Route stops with students: {len(route_stops)}")
        
        unmapped_stops = student_stops - route_stops
        if unmapped_stops:
            print(f"   ⚠️  {len(unmapped_stops)} student stops not in routes")
        
        return len(unmapped_stops) == 0
    
    def generate_summary(self):
        print("\n" + "="*50)
        print("DATA VALIDATION SUMMARY:")
        print("="*50)
        
        student_valid = self.validate_student_data()
        network_valid = self.validate_network_connectivity()
        route_times = self.validate_time_constraints()
        assignment_valid = self.validate_student_assignments()
        
        print(f"\n✅ Student data complete: {student_valid}")
        print(f"⚠️  Network connectivity: {network_valid}")
        print(f"⚠️  Time constraints: {(route_times['exceeds_limit'] == False).all()}")
        print(f"⚠️  Student assignments: {assignment_valid}")
        
        print(f"\nREADY FOR PHASE 1.3: Data Structure Preparation")
        
        return {
            'student_valid': student_valid,
            'network_valid': network_valid,
            'route_times': route_times,
            'assignment_valid': assignment_valid
        }

# Run validation
validator = VRPDataValidator()
results = validator.generate_summary()
