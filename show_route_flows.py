import json
import pandas as pd

class RouteFlowDisplay:
    def __init__(self):
        print("ROUTE LOCATION FLOWS")
        print("=" * 50)
        
        # Load optimized solution
        with open('optimized_final_solution.json', 'r') as f:
            self.solution = json.load(f)
    
    def display_all_route_flows(self):
        """Display location flow for each route"""
        
        routes = self.solution['routes']
        
        print(f"\nSHOWING LOCATION FLOW FOR ALL {len(routes)} ROUTES:")
        print("=" * 80)
        
        for route in routes:
            bus_id = route['bus_id']
            students = route['actual_students']
            time_min = route['total_time_minutes']
            
            # Status indicator
            if time_min <= 90:
                status = "🟢"
            elif time_min <= 120:
                status = "🟡"
            else:
                status = "🔴"
            
            print(f"\n{status} BUS {bus_id} - {students} students, {time_min:.1f} minutes")
            print("-" * 60)
            
            # Get route flow
            if 'stops' in route:
                stops = route['stops']
                flow = []
                
                for i, stop in enumerate(stops):
                    location = stop['name']
                    student_count = stop['students']
                    
                    if student_count > 0:
                        flow.append(f"{location} ({student_count} students)")
                    else:
                        flow.append(location)
                
                # Display flow
                print("ROUTE FLOW:")
                for i, stop in enumerate(flow):
                    if i == 0:
                        print(f"  START: {stop}")
                    elif i == len(flow) - 1:
                        print(f"    ↓")
                        print(f"  END:   {stop}")
                    else:
                        print(f"    ↓")
                        print(f"  STOP {i}: {stop}")
            
            else:
                # Fallback for routes without detailed stops
                print("  Route details not available")
        
        # Summary
        print("\n" + "=" * 80)
        print("ROUTE FLOW SUMMARY COMPLETE")
        print(f"Total routes displayed: {len(routes)}")
        print(f"Total students: {sum(r['actual_students'] for r in routes)}")
    
    def create_route_flow_csv(self):
        """Create CSV with route flows"""
        
        flow_data = []
        
        for route in self.solution['routes']:
            bus_id = route['bus_id']
            
            if 'stops' in route:
                stops = route['stops']
                
                # Create flow string
                flow_locations = []
                for stop in stops:
                    if stop['students'] > 0:
                        flow_locations.append(f"{stop['name']} ({stop['students']})")
                    else:
                        flow_locations.append(stop['name'])
                
                flow_string = " → ".join(flow_locations)
                
                flow_data.append({
                    'Bus_ID': bus_id,
                    'Students': route['actual_students'],
                    'Time_Minutes': round(route['total_time_minutes'], 1),
                    'Num_Stops': len([s for s in stops if s['students'] > 0]),
                    'Route_Flow': flow_string
                })
        
        # Save to CSV
        flow_df = pd.DataFrame(flow_data)
        flow_df.to_csv('route_flows.csv', index=False)
        
        print(f"\n✅ Route flows saved to route_flows.csv")
        
        return flow_df

# Display route flows
display = RouteFlowDisplay()
display.display_all_route_flows()
flow_df = display.create_route_flow_csv()
