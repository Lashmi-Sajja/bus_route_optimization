"""
VRP Solver Demo
Person 1: VRP Solver Core Developer

Demo script showing solver capabilities without OR-Tools dependency
"""

import json
import random

class VRPSolverDemo:
    def __init__(self, data_file_path):
        """Initialize demo solver"""
        self.data = self._load_data(data_file_path)
        self.time_matrix = self.data['time_matrix']
        self.stops = self.data['stops']
        self.fleet = self.data['fleet']
        self.demands = self._generate_realistic_demands()
        
    def _load_data(self, file_path):
        """Load data from JSON file"""
        with open(file_path, 'r') as f:
            return json.load(f)
    
    def _generate_realistic_demands(self):
        """Generate realistic student demand data"""
        random.seed(42)
        demands = [0] * len(self.stops)
        depot_idx = self.data['stop_to_index']['COLLEGE CAMPUS']
        
        for i in range(len(self.stops)):
            if i != depot_idx:
                demands[i] = random.randint(5, 25)
        
        return demands
    
    def create_data_model(self):
        """Create data model for solver"""
        return {
            'time_matrix': self.time_matrix,
            'demands': self.demands,
            'vehicle_capacities': [bus['capacity'] for bus in self.fleet['buses']],
            'num_vehicles': self.fleet['total_buses'],
            'depot': self.data['stop_to_index']['COLLEGE CAMPUS']
        }
    
    def generate_mock_solution(self):
        """Generate a mock solution for demonstration"""
        data_model = self.create_data_model()
        
        # Simple greedy assignment for demo
        routes = []
        remaining_stops = [i for i in range(len(self.stops)) if i != data_model['depot'] and self.demands[i] > 0]
        
        bus_id = 0
        while remaining_stops and bus_id < data_model['num_vehicles']:
            route_stops = [data_model['depot']]  # Start at depot
            route_load = 0
            route_time = 0
            
            # Add stops until capacity is reached
            while remaining_stops and route_load < data_model['vehicle_capacities'][bus_id]:
                # Find closest unvisited stop
                current_stop = route_stops[-1]
                closest_stop = min(remaining_stops, 
                                 key=lambda s: self.time_matrix[current_stop][s])
                
                if route_load + self.demands[closest_stop] <= data_model['vehicle_capacities'][bus_id]:
                    route_stops.append(closest_stop)
                    route_load += self.demands[closest_stop]
                    route_time += self.time_matrix[current_stop][closest_stop]
                    remaining_stops.remove(closest_stop)
                else:
                    break
            
            # Return to depot
            if len(route_stops) > 1:
                route_stops.append(data_model['depot'])
                route_time += self.time_matrix[route_stops[-2]][data_model['depot']]
                
                routes.append({
                    'route_id': f'Route_{bus_id + 1}',
                    'bus_id': f'Bus_{bus_id + 1}',
                    'stops': [self.stops[i] for i in route_stops],
                    'total_time': route_time,
                    'students_served': route_load,
                    'capacity_utilization': route_load / data_model['vehicle_capacities'][bus_id]
                })
            
            bus_id += 1
        
        total_time = sum(route['total_time'] for route in routes)
        total_students = sum(route['students_served'] for route in routes)
        
        return {
            'optimized_routes': routes,
            'summary': {
                'total_buses_used': len(routes),
                'total_time': total_time,
                'total_students': total_students,
                'average_route_time': total_time / len(routes) if routes else 0,
                'unserved_stops': len(remaining_stops)
            }
        }

def main():
    """Demo main function"""
    print("🚀 VRP Solver Demo")
    print("=" * 50)
    
    try:
        # Initialize solver
        solver = VRPSolverDemo('../OR_Tools/final_model_data.json')
        print("✅ Solver initialized successfully")
        
        # Show data summary
        data_model = solver.create_data_model()
        print(f"\n📊 Problem Summary:")
        print(f"   Stops: {len(solver.stops)}")
        print(f"   Buses: {data_model['num_vehicles']}")
        print(f"   Total demand: {sum(solver.demands)} students")
        print(f"   Depot: {solver.stops[data_model['depot']]}")
        
        # Generate solution
        print(f"\n🔄 Generating mock solution...")
        solution = solver.generate_mock_solution()
        
        # Display results
        print(f"\n✅ Solution Generated!")
        print(f"📈 Results Summary:")
        print(f"   Buses used: {solution['summary']['total_buses_used']}")
        print(f"   Students served: {solution['summary']['total_students']}")
        print(f"   Total time: {solution['summary']['total_time']} minutes")
        print(f"   Average route time: {solution['summary']['average_route_time']:.1f} minutes")
        print(f"   Unserved stops: {solution['summary']['unserved_stops']}")
        
        print(f"\n🚌 Route Details:")
        for route in solution['optimized_routes']:
            print(f"   {route['route_id']}: {route['students_served']} students, "
                  f"{route['total_time']} min, {route['capacity_utilization']:.2f} utilization")
            print(f"      Stops: {' → '.join(route['stops'][:3])}{'...' if len(route['stops']) > 3 else ''}")
        
        print(f"\n💡 Note: This is a demo using greedy algorithm.")
        print(f"   Real OR-Tools solver will provide optimal solutions.")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
