#!/usr/bin/env python3
"""Test the optimized system components"""

def test_travel_matrix():
    """Test travel matrix loading"""
    try:
        import json
        with open('travel_matrix.json', 'r') as f:
            data = json.load(f)
        
        print(f"✅ Travel matrix loaded: {len(data['locations'])} locations")
        print(f"✅ Matrix size: {len(data['distance_matrix'])}x{len(data['distance_matrix'][0])}")
        return True
    except Exception as e:
        print(f"❌ Travel matrix error: {e}")
        return False

def test_optimized_data_loader():
    """Test optimized data loader"""
    try:
        from optimized_data_loader import load_travel_matrix_data
        data = load_travel_matrix_data()
        
        print(f"✅ Data loader: {len(data['stops'])} stops, {data['total_students']} students")
        return True
    except Exception as e:
        print(f"❌ Data loader error: {e}")
        return False

def test_fast_solver():
    """Test fast VRP solver"""
    try:
        from optimized_data_loader import load_travel_matrix_data
        from fast_vrp_solver import FastVRPSolver
        
        data = load_travel_matrix_data()
        solver = FastVRPSolver(data)
        print(f"✅ Fast solver initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Fast solver error: {e}")
        return False

def main():
    print("🧪 Testing Optimized Bus Optimization System")
    print("=" * 50)
    
    # Test components
    print("\n1. Testing travel matrix...")
    matrix_ok = test_travel_matrix()
    
    print("\n2. Testing optimized data loader...")
    loader_ok = test_optimized_data_loader()
    
    print("\n3. Testing fast solver...")
    solver_ok = test_fast_solver()
    
    # Summary
    print(f"\n📊 TEST SUMMARY")
    print(f"Travel Matrix: {'✅ PASS' if matrix_ok else '❌ FAIL'}")
    print(f"Data Loader: {'✅ PASS' if loader_ok else '❌ FAIL'}")
    print(f"Fast Solver: {'✅ PASS' if solver_ok else '❌ FAIL'}")
    
    if matrix_ok and loader_ok and solver_ok:
        print(f"\n🎉 Optimized system ready for execution!")
        print(f"Run: python run_optimized_system.py")
        return True
    else:
        print(f"\n⚠️  System not ready - fix errors above")
        return False

if __name__ == "__main__":
    main()
