"""
Verification script for routing model builder setup.
Run this after installing: pip install ortools numpy
"""

def verify_imports():
    """Verify all required imports work."""
    try:
        from ortools.constraint_solver import routing_enums_pb2
        from ortools.constraint_solver import pywrapcp
        print("✓ OR-Tools imports successful")
        
        import sys, os
        sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'durga'))
        
        from modular_solver.demand_transformer import transform_demands_to_passenger_units
        print("✓ Demand transformer import successful")
        
        from routing_model_builder import create_routing_model
        print("✓ Routing model builder import successful")
        
        print("\n✓ All modules ready for integration!")
        return True
        
    except ImportError as e:
        print(f"✗ Import error: {e}")
        print("Install requirements: pip install ortools numpy")
        return False


if __name__ == "__main__":
    verify_imports()
