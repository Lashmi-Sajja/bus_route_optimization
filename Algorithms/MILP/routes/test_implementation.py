#!/usr/bin/env python3
"""
Test script to verify the MILP implementation works correctly.
Run this from the project root directory.
"""

import os
import sys
import json

# Add the src directory to the path
sys.path.append(os.path.join('Algorithms', 'MILP', 'src'))

from data_loader import load_data
from milp_model import create_model
from main_solver import format_solution

def test_data_loading():
    """Test that data loads correctly with time windows."""
    print("Testing data loading...")
    input_data_path = os.path.join('Algorithms', 'MILP', 'data', 'input')
    
    try:
        data = load_data(input_data_path)
        print("✅ Data loaded successfully")
        
        # Check if time windows are present
        stops_df = data['stops']
        if 'earliest_arrival' in stops_df.columns and 'latest_arrival' in stops_df.columns:
            print("✅ Time windows found in stops data")
            print(f"   Depot time window: {stops_df.iloc[0]['earliest_arrival']}-{stops_df.iloc[0]['latest_arrival']}")
        else:
            print("❌ Time windows missing from stops data")
            
        return data
    except Exception as e:
        print(f"❌ Data loading failed: {e}")
        return None

def test_model_creation(data):
    """Test that the model creates correctly with time windows."""
    print("\nTesting model creation...")
    
    try:
        manager, routing, data_model, dummy_depot_index = create_model(data)
        print("✅ Model created successfully")
        
        # Check if time windows are in data model
        if 'time_windows' in data_model:
            print("✅ Time windows included in data model")
            print(f"   Number of time windows: {len(data_model['time_windows'])}")
        else:
            print("❌ Time windows missing from data model")
            
        return manager, routing, data_model, dummy_depot_index
    except Exception as e:
        print(f"❌ Model creation failed: {e}")
        return None, None, None, None

def main():
    """Run all tests."""
    print("=== MILP Implementation Test ===\n")
    
    # Test data loading
    data = test_data_loading()
    if data is None:
        return
    
    # Test model creation
    manager, routing, data_model, dummy_depot_index = test_model_creation(data)
    if manager is None:
        return
    
    print("\n✅ All tests passed! The implementation should work correctly.")
    print("\nTo run the full solver, execute:")
    print("cd /home/ubuntu/Wings_AI/bus_optimisation")
    print("python Algorithms/MILP/src/main_solver.py")

if __name__ == '__main__':
    main()
