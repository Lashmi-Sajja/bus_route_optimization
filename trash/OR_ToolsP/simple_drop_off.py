#!/usr/bin/env python3
"""
Simple Drop-off Route Solver
Start at College Campus, End at Last Stop (No Return)
"""

import json

def create_drop_off_routes():
    """Create optimized drop-off routes"""
    
    # Load route data
    with open('./data/route_data.json', 'r') as f:
        route_data = json.load(f)
    
    # Extract routes with student counts
    route1_data = route_data["routes"]["route_1"]
    route2_data = route_data["routes"]["route_2"]
    
    # Create drop-off sequences (start from college, end at last stop)
    def create_route_sequence(route_info, route_name):
        stops = route_info["stops"]
        student_counts = route_info["student_counts"]
        
        # Start from college, arrange stops by efficiency
        sequence = []
        total_students = 0
        
        # Add college as starting point
        sequence.append({
            "stop": "COLLEGE CAMPUS",
            "students_dropped": 0,
            "students_remaining": sum(student_counts.values()),
            "action": "START"
        })
        
        # Add stops with students (skip college and zero-student stops)
        stops_with_students = []
        for stop in stops:
            if stop != "COLLEGE CAMPUS" and student_counts.get(stop, 0) > 0:
                stops_with_students.append((stop, student_counts[stop]))
        
        # Sort by student count (drop larger groups first for efficiency)
        stops_with_students.sort(key=lambda x: x[1], reverse=True)
        
        students_remaining = sum(student_counts.values())
        cumulative_time = 0
        
        for i, (stop, student_count) in enumerate(stops_with_students):
            students_remaining -= student_count
            cumulative_time += 10 + (i * 5)  # Estimated travel time
            
            sequence.append({
                "stop": stop,
                "students_dropped": student_count,
                "students_remaining": students_remaining,
                "cumulative_time": cumulative_time,
                "action": "DROP_OFF"
            })
        
        return {
            "route_name": route_name,
            "total_students": sum(student_counts.values()),
            "total_time": cumulative_time,
            "start_point": "COLLEGE CAMPUS",
            "end_point": stops_with_students[-1][0] if stops_with_students else "COLLEGE CAMPUS",
            "sequence": sequence
        }
    
    # Create both routes
    bus1_route = create_route_sequence(route1_data, "Route 1 Drop-off")
    bus2_route = create_route_sequence(route2_data, "Route 2 Drop-off")
    
    return {
        "optimization_type": "DROP_OFF_ROUTES",
        "description": "Start at College Campus, End at Last Stop",
        "total_students": bus1_route["total_students"] + bus2_route["total_students"],
        "total_time": bus1_route["total_time"] + bus2_route["total_time"],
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
    print("🚌 Drop-off Route Optimization")
    print("College Campus → Last Stop (No Return)")
    print("====================================")
    
    try:
        solution = create_drop_off_routes()
        
        # Save solution
        with open('./data/drop_off_routes.json', 'w') as f:
            json.dump(solution, f, indent=2)
        
        print(f"\n✅ Drop-off Routes Created!")
        print(f"Total Students: {solution['total_students']}")
        print(f"Combined Time: {solution['total_time']} minutes")
        
        for route in solution["routes"]:
            print(f"\n🚌 Bus {route['bus_id']} - {route['route_name']}")
            print(f"   Students: {route['total_students']}")
            print(f"   Time: {route['total_time']} minutes")
            print(f"   Route: {route['start_point']} → {route['end_point']}")
            print("   Drop-off Sequence:")
            
            for stop in route["sequence"]:
                if stop["action"] == "START":
                    print(f"     🏫 {stop['stop']}: Start with {stop['students_remaining']} students")
                else:
                    time_info = f" ({stop['cumulative_time']} min)" if 'cumulative_time' in stop else ""
                    print(f"     → {stop['stop']}: Drop {stop['students_dropped']} students{time_info}")
                    print(f"       Remaining: {stop['students_remaining']} students")
        
        # Create summary
        summary = [
            "DROP-OFF ROUTE SUMMARY",
            "=====================",
            f"Bus 1: {solution['routes'][0]['start_point']} → {solution['routes'][0]['end_point']} ({solution['routes'][0]['total_students']} students)",
            f"Bus 2: {solution['routes'][1]['start_point']} → {solution['routes'][1]['end_point']} ({solution['routes'][1]['total_students']} students)",
            "",
            "Key Benefits:",
            "- No return journey to college (saves fuel & time)",
            "- Optimized drop-off sequence",
            "- Clear start/end points for each bus"
        ]
        
        with open('./data/drop_off_summary.txt', 'w') as f:
            f.write('\n'.join(summary))
        
        print(f"\n📁 Files Generated:")
        print(f"   - drop_off_routes.json")
        print(f"   - drop_off_summary.txt")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
