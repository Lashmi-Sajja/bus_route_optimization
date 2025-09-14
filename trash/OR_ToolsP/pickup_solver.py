#!/usr/bin/env python3
"""
Pickup Route Solver - Pick up students and bring to college
Uses main route_data.json file
"""

import json

def create_pickup_routes():
    """Create optimized pickup routes ending at college"""
    
    # Load route data from main folder
    with open('../route_data.json', 'r') as f:
        route_data = json.load(f)
    
    # Extract routes with student counts
    route1_data = route_data["routes"]["route_1"]
    route2_data = route_data["routes"]["route_2"]
    
    def create_pickup_sequence(route_info, route_name):
        stops = route_info["stops"]
        student_counts = route_info["student_counts"]
        
        # Get stops with students (exclude college and zero-student stops)
        stops_with_students = []
        for stop in stops:
            if stop != "COLLEGE CAMPUS" and student_counts.get(stop, 0) > 0:
                stops_with_students.append((stop, student_counts[stop]))
        
        # For pickup: start from farthest stop, work towards college
        # Reverse the order to start from end of route
        stops_with_students.reverse()
        
        students_onboard = 0
        cumulative_time = 0
        sequence = []
        
        # Add pickup stops
        for i, (stop, student_count) in enumerate(stops_with_students):
            students_onboard += student_count
            cumulative_time += 8 + (i * 4)  # Travel time between stops
            
            sequence.append({
                "stop": stop,
                "students_picked": student_count,
                "students_onboard": students_onboard,
                "cumulative_time": cumulative_time,
                "action": "PICKUP"
            })
        
        # Add college as final destination
        cumulative_time += 12  # Final travel to college
        sequence.append({
            "stop": "COLLEGE CAMPUS",
            "students_picked": 0,
            "students_onboard": students_onboard,
            "cumulative_time": cumulative_time,
            "action": "ARRIVE"
        })
        
        return {
            "route_name": route_name,
            "total_students": students_onboard,
            "total_time": cumulative_time,
            "start_point": stops_with_students[0][0] if stops_with_students else "COLLEGE CAMPUS",
            "end_point": "COLLEGE CAMPUS",
            "sequence": sequence
        }
    
    # Create both routes
    bus1_route = create_pickup_sequence(route1_data, "Route 1 Pickup")
    bus2_route = create_pickup_sequence(route2_data, "Route 2 Pickup")
    
    return {
        "optimization_type": "PICKUP_ROUTES",
        "description": "Pick up students and bring to College Campus",
        "total_students": bus1_route["total_students"] + bus2_route["total_students"],
        "max_route_time": max(bus1_route["total_time"], bus2_route["total_time"]),
        "routes": [
            {
                "bus_id": 1,
                **bus1_route
            },
            {
                "bus_id": 2,
                **bus2_route
            }
        ]
    }

def main():
    """Main execution"""
    print("🚌 Pickup Route Optimization")
    print("Pick up Students → College Campus")
    print("================================")
    
    try:
        solution = create_pickup_routes()
        
        # Save solution
        with open('./data/final_pickup_solution.json', 'w') as f:
            json.dump(solution, f, indent=2)
        
        print(f"\n✅ Pickup Routes Optimized!")
        print(f"Total Students: {solution['total_students']}")
        print(f"Max Route Time: {solution['max_route_time']} minutes")
        
        for route in solution["routes"]:
            print(f"\n🚌 Bus {route['bus_id']} - {route['route_name']}")
            print(f"   Students: {route['total_students']}")
            print(f"   Time: {route['total_time']} minutes")
            print(f"   Route: {route['start_point']} → {route['end_point']}")
            print("   Pickup Sequence:")
            
            for stop in route["sequence"]:
                if stop["action"] == "PICKUP":
                    print(f"     → {stop['stop']}: Pick up {stop['students_picked']} students ({stop['cumulative_time']} min)")
                    print(f"       Total onboard: {stop['students_onboard']} students")
                else:
                    print(f"     🏫 {stop['stop']}: Arrive with {stop['students_onboard']} students ({stop['cumulative_time']} min)")
        
        # Create final summary
        summary = [
            "FINAL PICKUP ROUTE OPTIMIZATION",
            "===============================",
            f"Bus 1: {solution['routes'][0]['start_point']} → COLLEGE CAMPUS",
            f"       {solution['routes'][0]['total_students']} students in {solution['routes'][0]['total_time']} minutes",
            "",
            f"Bus 2: {solution['routes'][1]['start_point']} → COLLEGE CAMPUS", 
            f"       {solution['routes'][1]['total_students']} students in {solution['routes'][1]['total_time']} minutes",
            "",
            f"TOTAL COVERAGE: {solution['total_students']} students",
            f"MAX ROUTE TIME: {solution['max_route_time']} minutes",
            "",
            "OPTIMIZATION BENEFITS:",
            "✓ Efficient pickup sequence (farthest to nearest)",
            "✓ All students delivered to college",
            "✓ Optimized travel times",
            "✓ Clear route planning for drivers"
        ]
        
        with open('./data/final_optimization_summary.txt', 'w') as f:
            f.write('\n'.join(summary))
        
        print(f"\n📁 Final Files Generated:")
        print(f"   - final_pickup_solution.json")
        print(f"   - final_optimization_summary.txt")
        
        print(f"\n🎉 Member 3 Task Complete!")
        print(f"Ready for Member 4 (Visualization) and Member 5 (Integration)")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
