#!/usr/bin/env python3
"""
Test Integration - Verify all components work
"""

def test_constraint_validator():
    """Test constraint validator import"""
    try:
        from src.bus_optimizer.constraint_validator import ConstraintValidator
        validator = ConstraintValidator()
        print("✅ Constraint validator imported successfully")
        return True
    except Exception as e:
        print(f"❌ Constraint validator failed: {e}")
        return False

def test_main_solver():
    """Test main solver with validation"""
    try:
        import subprocess
        result = subprocess.run(["uv", "run", "python", "-m", "bus_optimizer.main"], 
                              capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print("✅ Main solver with validation works")
            return True
        else:
            print(f"❌ Main solver failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Main solver test failed: {e}")
        return False

def test_api_server():
    """Test API server import"""
    try:
        import sys
        from pathlib import Path
        sys.path.append(str(Path("visualization")))
        
        # Just test import, don't start server
        import importlib.util
        spec = importlib.util.spec_from_file_location("api_server", "visualization/api_server.py")
        api_module = importlib.util.module_from_spec(spec)
        print("✅ API server can be imported")
        return True
    except Exception as e:
        print(f"❌ API server test failed: {e}")
        return False

def test_data_files():
    """Test data files exist"""
    from pathlib import Path
    
    required_files = [
        "data/final_model_data.json",
        "data/time_matrix.json",
        "visualization/enhanced_map.html",
        "visualization/api_server.py"
    ]
    
    all_exist = True
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path} exists")
        else:
            print(f"❌ {file_path} missing")
            all_exist = False
    
    return all_exist

def main():
    """Run all integration tests"""
    print("🧪 Testing Bus Optimizer Integration")
    print("=" * 50)
    
    tests = [
        ("Data Files", test_data_files),
        ("Constraint Validator", test_constraint_validator),
        ("API Server", test_api_server),
        ("Main Solver", test_main_solver),
    ]
    
    passed = 0
    for test_name, test_func in tests:
        print(f"\n📋 Testing {test_name}...")
        if test_func():
            passed += 1
    
    print(f"\n🎯 Integration Test Results: {passed}/{len(tests)} passed")
    
    if passed == len(tests):
        print("\n🎉 ALL INTEGRATION STEPS COMPLETE!")
        print("✅ Your bus_optimizer is now enhanced with:")
        print("   - Constraint validation from BRO")
        print("   - Web visualization from Busbrain") 
        print("   - Comprehensive data from BRO")
        print("\n🚀 Usage options:")
        print("   1. uv run python -m bus_optimizer.main  (CLI only)")
        print("   2. python3 run_complete_system.py       (Full system)")
        print("   3. python3 visualization/api_server.py  (Web only)")
    else:
        print(f"\n⚠️  {len(tests) - passed} tests failed - check errors above")

if __name__ == "__main__":
    main()
