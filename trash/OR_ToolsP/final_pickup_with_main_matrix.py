#!/usr/bin/env python3
"""
Final Pickup Route Solver using main time_matrix.json
Following exact stop order with real travel times
"""

import json

def create_final_pickup_solution():
    """Create pickup routes using main time_matrix.json"""
    
    # Load route data and main time matrix
    with open('../route_data.json', 'r') as f:
        route_data = json.load(f)
    
    with open('../time_matrix.json', 'r') as f:
        time_data = json.load(f)
    
    time_matrix = time_data["time_matrix"]
    
    def create_route_with_real_matrix(route_info, route_name):
        stops = route_info["stops"]
        student_counts = route_info["student_counts"]
        
        sequence = []
        students_onboard = 0
        cumulative_time = 0
        previous_stop = None
        
        for stop in stops:
            student_count = student_counts.get(stop, 0)
            
            # Get real travel time from previous stop
            if previous_stop and stop in time_matrix.get(previous_stop, {}):
                travel_time = time_matrix[previous_stop][stop]
                cumulative_time += travel_time
            elif previous_stop is None:
                cumulative_time = 0  # Starting point
            else:
                cumulative_time += 10  # Default if connection not found
            
            if stop == "COLLEGE CAMPUS":
                # Final destination
                sequence.append({
                    "stop": stop,
                    "students_picked": 0,
                    "students_onboard": students_onboard,
                    "cumulative_time": round(cumulative_time, 1),
                    "action": "ARRIVE"
                })
            elif student_count > 0:
                # Pickup stop
                students_onboard += student_count
                sequence.append({
                    "stop": stop,
                    "students_picked": student_count,
                    "students_onboard": students_onboard,
                    "cumulative_time": round(cumulative_time, 1),
                    "action": "PICKUP"
                })
            else:
                # Pass through
                sequence.append({
                    "stop": stop,
                    "students_picked": 0,
                    "students_onboard": students_onboard,
                    "cumulative_time": round(cumulative_time, 1),
                    "action": "PASS_THROUGH"
                })
            
            previous_stop = stop
        
        return {
            "route_name": route_name,
            "total_students": students_onboard,
            "total_time": round(cumulative_time, 1),
            "start_point": stops[0],
            "end_point": "COLLEGE CAMPUS",
            "sequence": sequence
        }
    
    # Create routes with real time matrix
    bus1_route = create_route_with_real_matrix(route_data["routes"]["route_1"], "Route 1")
    bus2_route = create_route_with_real_matrix(route_data["routes"]["route_2"], "Route 2")
    
    return {
        "optimization_type": "FINAL_PICKUP_SOLUTION",
        "description": "Pickup routes using main time_matrix.json with real travel times",
        "total_students": bus1_route["total_students"] + bus2_route["total_students"],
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
    print("🚌 FINAL Pickup Solution with Main Time Matrix")
    print("Using ../time_matrix.json for real travel times")
    print("==============================================")
    
    try:
        solution = create_final_pickup_solution()
        
        # Save final solution
        with open('./data/FINAL_PICKUP_SOLUTION.json', 'w') as f:
            json.dump(solution, f, indent=2)
        
        print(f"\n✅ FINAL SOLUTION COMPLETE!")
        print(f"Total Students: {solution['total_students']}")
        
        for route in solution["routes"]:
            print(f"\n🚌 Bus {route['bus_id']} - {route['route_name']}")
            print(f"   Students: {route['total_students']}")
            print(f"   Total Time: {route['total_time']} minutes ({route['total_time']/60:.1f} hours)")
            print(f"   Route: {route['start_point']} → {route['end_point']}")
            print("   Stop Sequence (Real Travel Times):")
            
            for stop in route["sequence"]:
                if stop["action"] == "PICKUP":
                    print(f"     → {stop['stop']}: Pick up {stop['students_picked']} students ({stop['cumulative_time']} min)")
                elif stop["action"] == "ARRIVE":
                    print(f"     🏫 {stop['stop']}: Arrive with {stop['students_onboard']} students ({stop['cumulative_time']} min)")
                else:
                    print(f"     • {stop['stop']}: Pass through ({stop['cumulative_time']} min)")
        
        print(f"\n📁 FINAL FILE: FINAL_PICKUP_SOLUTION.json")
        print(f"🎉 Ready for Member 4 (Visualization) & Member 5 (Integration)!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
