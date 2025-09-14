#!/usr/bin/env python3
"""
Pickup Route Solver - Following exact stop order from route_data.json
Ascending order as specified in the file
"""

import json

def create_ordered_pickup_routes():
    """Create pickup routes following exact stop order from route_data.json"""
    
    # Load route data
    with open('../route_data.json', 'r') as f:
        route_data = json.load(f)
    
    def create_ordered_sequence(route_info, route_name):
        stops = route_info["stops"]
        student_counts = route_info["student_counts"]
        
        sequence = []
        students_onboard = 0
        cumulative_time = 0
        
        # Follow exact order from route_data.json (ascending order)
        for i, stop in enumerate(stops):
            student_count = student_counts.get(stop, 0)
            
            if stop == "COLLEGE CAMPUS":
                # Final destination
                sequence.append({
                    "stop": stop,
                    "students_picked": 0,
                    "students_onboard": students_onboard,
                    "cumulative_time": cumulative_time,
                    "action": "ARRIVE"
                })
            elif student_count > 0:
                # Pickup stop
                students_onboard += student_count
                cumulative_time += 8 + (i * 3)  # Travel time
                
                sequence.append({
                    "stop": stop,
                    "students_picked": student_count,
                    "students_onboard": students_onboard,
                    "cumulative_time": cumulative_time,
                    "action": "PICKUP"
                })
            else:
                # Pass through (no students)
                cumulative_time += 5 + (i * 2)  # Less time for pass-through
                
                sequence.append({
                    "stop": stop,
                    "students_picked": 0,
                    "students_onboard": students_onboard,
                    "cumulative_time": cumulative_time,
                    "action": "PASS_THROUGH"
                })
        
        return {
            "route_name": route_name,
            "total_students": students_onboard,
            "total_time": cumulative_time,
            "start_point": stops[0],
            "end_point": "COLLEGE CAMPUS",
            "sequence": sequence
        }
    
    # Create routes following exact order
    bus1_route = create_ordered_sequence(route_data["routes"]["route_1"], "Route 1")
    bus2_route = create_ordered_sequence(route_data["routes"]["route_2"], "Route 2")
    
    return {
        "optimization_type": "ORDERED_PICKUP_ROUTES",
        "description": "Pickup routes following exact stop order from route_data.json",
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
    print("🚌 Ordered Pickup Route Solution")
    print("Following exact stop order from route_data.json")
    print("==============================================")
    
    try:
        solution = create_ordered_pickup_routes()
        
        # Save solution
        with open('./data/ordered_pickup_solution.json', 'w') as f:
            json.dump(solution, f, indent=2)
        
        print(f"\n✅ Ordered Pickup Routes Created!")
        print(f"Total Students: {solution['total_students']}")
        
        for route in solution["routes"]:
            print(f"\n🚌 Bus {route['bus_id']} - {route['route_name']}")
            print(f"   Students: {route['total_students']}")
            print(f"   Time: {route['total_time']} minutes")
            print(f"   Route: {route['start_point']} → {route['end_point']}")
            print("   Stop Sequence (Ascending Order):")
            
            for stop in route["sequence"]:
                if stop["action"] == "PICKUP":
                    print(f"     → {stop['stop']}: Pick up {stop['students_picked']} students ({stop['cumulative_time']} min)")
                elif stop["action"] == "ARRIVE":
                    print(f"     🏫 {stop['stop']}: Arrive with {stop['students_onboard']} students ({stop['cumulative_time']} min)")
                else:
                    print(f"     • {stop['stop']}: Pass through ({stop['cumulative_time']} min)")
        
        print(f"\n📁 File Generated: ordered_pickup_solution.json")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
