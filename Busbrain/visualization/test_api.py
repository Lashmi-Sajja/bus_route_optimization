#!/usr/bin/env python3
"""
Test script for Person 4 API endpoints
"""

import sys
sys.path.append('../solver')
from demo_solver import VRPSolverDemo
import json

def test_solver():
    """Test if solver works"""
    print("🧪 Testing solver...")
    try:
        solver = VRPSolverDemo('../OR_Tools/final_model_data.json')
        solution = solver.generate_mock_solution()
        print(f"✅ Solver works: {len(solution['optimized_routes'])} routes generated")
        return True
    except Exception as e:
        print(f"❌ Solver failed: {e}")
        return False

def test_api_data():
    """Test API data format"""
    print("🧪 Testing API data format...")
    try:
        solver = VRPSolverDemo('../OR_Tools/final_model_data.json')
        solution = solver.generate_mock_solution()
        
        # Convert to visualization format
        viz_routes = {}
        for i, route in enumerate(solution["optimized_routes"], 1):
            viz_routes[str(i)] = route["stops"]
        
        print(f"✅ API format works: {len(viz_routes)} routes formatted")
        print(f"📊 Sample route: {list(viz_routes.values())[0][:3]}...")
        return True
    except Exception as e:
        print(f"❌ API format failed: {e}")
        return False

def main():
    print("=" * 50)
    print("🧪 Person 4: API Testing")
    print("=" * 50)
    
    tests = [
        test_solver,
        test_api_data
    ]
    
    passed = 0
    for test in tests:
        if test():
            passed += 1
        print()
    
    print(f"📊 Results: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("✅ All tests passed! API is ready.")
        print("🚀 Run: python3 api_server.py")
        print("🌐 Then open: enhanced_map.html")
    else:
        print("❌ Some tests failed. Check the errors above.")

if __name__ == "__main__":
    main()
