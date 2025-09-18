"""
Test Data Loading
Person 1: VRP Solver Core Developer

Test script to validate data loading without OR-Tools dependency
"""

import json
import sys
import os

def load_data(file_path):
    """Load data from JSON file"""
    with open(file_path, 'r') as f:
        return json.load(f)

def extract_demands(data):
    """Extract student demands for each stop from route data"""
    demands = [0] * len(data['stops'])
    
    # Extract demands from existing routes
    if 'routes' in data:
        for route_key, route_data in data['routes'].items():
            if 'stops' in route_data and isinstance(route_data['stops'], dict):
                for stop, demand in route_data['stops'].items():
                    if stop in data['stop_to_index']:
                        stop_idx = data['stop_to_index'][stop]
                        demands[stop_idx] += demand
    
    # Set depot (COLLEGE CAMPUS) demand to 0
    depot_idx = data['stop_to_index']['COLLEGE CAMPUS']
    demands[depot_idx] = 0
    
    return demands

def validate_data_structure(data):
    """Validate the data structure"""
    print("🔍 Validating data structure...")
    
    # Check required keys
    required_keys = ['stops', 'stop_to_index', 'time_matrix', 'fleet']
    for key in required_keys:
        if key not in data:
            print(f"❌ Missing required key: {key}")
            return False
        else:
            print(f"✅ Found key: {key}")
    
    # Check matrix dimensions
    num_stops = len(data['stops'])
    matrix_size = len(data['time_matrix'])
    
    print(f"📊 Number of stops: {num_stops}")
    print(f"📊 Time matrix size: {matrix_size}x{len(data['time_matrix'][0]) if data['time_matrix'] else 0}")
    
    if matrix_size != num_stops:
        print(f"❌ Matrix size mismatch: {matrix_size} != {num_stops}")
        return False
    
    # Check fleet data
    fleet = data['fleet']
    print(f"🚌 Fleet size: {fleet['total_buses']} buses")
    print(f"🚌 Default capacity: {fleet['default_capacity']} students")
    
    return True

def main():
    """Main test function"""
    print("🚀 Testing VRP Solver Data Loading")
    print("=" * 50)
    
    # Get data file path
    data_file = '../OR_Tools/final_model_data.json'
    
    if not os.path.exists(data_file):
        print(f"❌ Data file not found: {data_file}")
        return
    
    try:
        # Load data
        print("📂 Loading data...")
        data = load_data(data_file)
        print("✅ Data loaded successfully")
        
        # Validate structure
        if not validate_data_structure(data):
            print("❌ Data validation failed")
            return
        
        # Extract demands
        print("\n📈 Extracting student demands...")
        demands = extract_demands(data)
        
        # Print demand summary
        total_demand = sum(demands)
        non_zero_demands = [d for d in demands if d > 0]
        
        print(f"📊 Total student demand: {total_demand}")
        print(f"📊 Stops with demand: {len(non_zero_demands)}")
        if non_zero_demands:
            print(f"📊 Average demand per active stop: {sum(non_zero_demands)/len(non_zero_demands):.1f}")
        else:
            print("📊 No stops with demand found - using default demand generation")
        
        # Show top demand stops
        print("\n🔝 Top 5 demand stops:")
        stop_demands = [(data['stops'][i], demands[i]) for i in range(len(demands)) if demands[i] > 0]
        stop_demands.sort(key=lambda x: x[1], reverse=True)
        
        for i, (stop, demand) in enumerate(stop_demands[:5]):
            print(f"   {i+1}. {stop}: {demand} students")
        
        # Check depot
        depot_idx = data['stop_to_index']['COLLEGE CAMPUS']
        print(f"\n🏫 Depot (COLLEGE CAMPUS) index: {depot_idx}")
        print(f"🏫 Depot demand: {demands[depot_idx]} (should be 0)")
        
        print("\n✅ All tests passed! Data is ready for VRP solver.")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
