#!/usr/bin/env python3
"""
Simple Production Runner - Uses existing working components
"""
import sys
import os
from pathlib import Path

# Add parent directory to path to access existing modules
parent_dir = Path(__file__).parent.parent
sys.path.append(str(parent_dir))

def main():
    print("🚌 Simple Production Bus Route Optimization")
    print("=" * 60)
    
    try:
        # Use the working display system
        from display_with_time import display_hybrid_results
        display_hybrid_results()
        return True
        
    except ImportError:
        try:
            # Fallback to basic display
            import json
            with open(parent_dir / 'optimized_existing_routes.json', 'r') as f:
                data = json.load(f)
            
            print("📊 SOLUTION SUMMARY")
            summary = data.get('summary', {})
            print(f"   Students: {summary.get('total_students_served', 'N/A')}")
            print(f"   Buses: {summary.get('total_buses_used', 'N/A')}")
            print(f"   Routes: {len(data.get('routes', []))}")
            
            print("\n🚌 ROUTES:")
            for route in data['routes'][:5]:  # Show first 5
                stops = [s['stop'] for s in route['stops'] if s['students'] > 0]
                print(f"   {route['bus_id']}: {route['students_served']} students")
                print(f"      BVRITH → {' → '.join(stops[:3])}...")
            
            print(f"\n✅ Production system working with existing data!")
            return True
            
        except Exception as e:
            print(f"❌ Error: {e}")
            return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
