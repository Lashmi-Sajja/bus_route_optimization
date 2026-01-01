#!/usr/bin/env python3

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / "src"))

from data_processor import DataProcessor

def test_data_processor():
    """Test the data processing module"""
    print("Testing Data Processing Module...")
    print("=" * 50)
    
    # Initialize processor
    processor = DataProcessor()
    
    # Test summary stats
    print("1. Getting Summary Statistics:")
    stats = processor.get_summary_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n2. Loading Existing Routes:")
    existing_routes = processor.load_existing_routes()
    print(f"   Found {len(existing_routes)} existing routes")
    for route_num, stops in list(existing_routes.items())[:3]:
        print(f"   Route {route_num}: {len(stops)} stops")
    
    print("\n3. Creating Optimization Data:")
    try:
        opt_data = processor.create_optimization_data()
        print(f"   ✅ Success! Created optimization data structure")
        print(f"   - Total stops: {len(opt_data['all_stops'])}")
        print(f"   - Distance matrix shape: {opt_data['distance_matrix'].shape}")
        print(f"   - Depot index: {opt_data['depot_index']}")
        print(f"   - Total demand: {sum(opt_data['demands'])}")
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n4. Sample Stop Mapping:")
    stop_mapping = processor.create_stop_mapping(processor.extract_all_unique_stops(
        processor.load_student_data(), 
        processor.load_existing_routes()
    ))
    sample_stops = list(stop_mapping.items())[:5]
    for stop, idx in sample_stops:
        print(f"   {stop}: {idx}")
    
    print("\nData Processing Module Test Complete! ✅")

if __name__ == "__main__":
    test_data_processor()
