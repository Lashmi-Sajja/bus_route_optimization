#!/usr/bin/env python3
"""Test the enhanced system components"""

def test_imports():
    """Test that all enhanced components can be imported"""
    try:
        from enhanced_vrp_solver import EnhancedVRPSolver
        print("✅ EnhancedVRPSolver imported successfully")
        
        from constraint_validator_enhanced import EnhancedConstraintValidator
        print("✅ EnhancedConstraintValidator imported successfully")
        
        from output_formatter_enhanced import EnhancedOutputFormatter
        print("✅ EnhancedOutputFormatter imported successfully")
        
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_data_loading():
    """Test data loading"""
    try:
        import json
        import pandas as pd
        
        # Check if required data files exist
        with open('data/final_model_data.json', 'r') as f:
            data = json.load(f)
        print(f"✅ Loaded optimization data: {len(data['stops'])} stops")
        
        coords_df = pd.read_csv('data/locations_with_coords.csv')
        print(f"✅ Loaded coordinates: {len(coords_df)} locations")
        
        return True
    except Exception as e:
        print(f"❌ Data loading error: {e}")
        return False

def main():
    print("🧪 Testing Enhanced Bus Optimization System")
    print("=" * 50)
    
    # Test imports
    print("\n1. Testing component imports...")
    imports_ok = test_imports()
    
    # Test data loading
    print("\n2. Testing data loading...")
    data_ok = test_data_loading()
    
    # Summary
    print(f"\n📊 TEST SUMMARY")
    print(f"Imports: {'✅ PASS' if imports_ok else '❌ FAIL'}")
    print(f"Data Loading: {'✅ PASS' if data_ok else '❌ FAIL'}")
    
    if imports_ok and data_ok:
        print(f"\n🎉 Enhanced system ready for execution!")
        print(f"Run: python run_enhanced_system.py")
        return True
    else:
        print(f"\n⚠️  System not ready - fix errors above")
        return False

if __name__ == "__main__":
    main()
