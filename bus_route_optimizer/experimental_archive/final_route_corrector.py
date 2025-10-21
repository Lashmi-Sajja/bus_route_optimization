#!/usr/bin/env python3
"""
Final Route Corrector - Uses only locations with valid coordinates
"""

import json
import pandas as pd
from typing import Dict, List

class FinalRouteCorrector:
    def __init__(self):
        self.load_data()
        self.create_valid_reference_routes()
    
    def load_data(self):
        """Load data and create location mappings"""
        with open('optimization_results.json', 'r') as f:
            self.optimization_data = json.load(f)
        
        # Load coordinates
        self.coords_df = pd.read_csv('locations_with_coords.csv')
        self.valid_locations = set(self.coords_df['name'])
        
        # Create location mapping
        self.location_map = {
            'BVRITH': 'BVRITH (COLLEGE CAMPUS)',
            'COLLEGE CAMPUS': 'BVRITH (COLLEGE CAMPUS)',
            'College Campus': 'College Campus'
        }
    
    def create_valid_reference_routes(self):
        """Create reference routes using only locations with coordinates"""
        # Filter locations that exist in coordinates file
        all_locations = list(self.valid_locations)
        
        # Create 3 main route patterns based on geographical clusters
        self.reference_routes = {
            1: [  # North-West Route
                'BVRITH (COLLEGE CAMPUS)', 'MIYAPUR', 'BACHUPALLY', 'NIZAMPET X ROAD',
                'BHASHYAM SCHOOL', 'HYDERNAGAR', 'CALAVARY TEMPLE', 'MIYAPUR X ROAD',
                'ALLWYN COLONY X  ROAD', 'HAFEEZPET', 'KONDAPUR', 'BVRITH (COLLEGE CAMPUS)'
            ],
            2: [  # South-West Route  
                'BVRITH (COLLEGE CAMPUS)', 'CHANDANAGAR', 'MADINAGUDA', 'LINGAMPALLY X ROADS',
                'PATANCHERU', 'BEERAMGUDA', 'R C PURAM', 'MUTHANGI', 'ASHOK NAGAR',
                'SANGAREDDY X ROAD', 'ISNAPUR', 'BVRITH (COLLEGE CAMPUS)'
            ],
            3: [  # North-East Route
                'BVRITH (COLLEGE CAMPUS)', 'BACHUPALLY', 'KOMPALLY', 'JEEDIMETLA',
                'SUCHITHRA', 'BOWENPALLY', 'TIRUMALGIRI', 'AS RAO NAGAR', 'DAMMAIGUDA',
                'KUSHAY GUDA BUS DEPOT', 'NAGARAM', 'BVRITH (COLLEGE CAMPUS)'
            ]
        }
        
        # Filter routes to only include valid locations
        for route_id in self.reference_routes:
            valid_stops = []
            for stop in self.reference_routes[route_id]:
                if stop in self.valid_locations:
                    valid_stops.append(stop)
            self.reference_routes[route_id] = valid_stops
    
    def create_corrected_routes(self) -> Dict:
        """Create geographically valid routes"""
        corrected_data = {
            "routes": [],
            "summary": self.optimization_data["summary"].copy(),
            "validation_status": "CORRECTED_FOR_HYDERABAD_GEOGRAPHY"
        }
        
        # Distribute routes across the 3 reference patterns
        route_assignments = [1, 2, 3] * 5  # 15 routes total
        
        for i, route in enumerate(self.optimization_data["routes"]):
            ref_route_id = route_assignments[i]
            ref_stops = self.reference_routes[ref_route_id].copy()
            
            # Adjust route length based on student count
            students = route["students_served"]
            if students < 30:
                # Shorter route for fewer students
                route_stops = ref_stops[:min(6, len(ref_stops))]
            elif students > 45:
                # Longer route for more students  
                route_stops = ref_stops
            else:
                # Medium route
                route_stops = ref_stops[:min(8, len(ref_stops))]
            
            # Ensure route starts at college (one-way route)
            if route_stops[0] != 'BVRITH (COLLEGE CAMPUS)':
                route_stops.insert(0, 'BVRITH (COLLEGE CAMPUS)')
            # Remove return to college for one-way routes
            if len(route_stops) > 1 and route_stops[-1] == 'BVRITH (COLLEGE CAMPUS)':
                route_stops.pop()
            
            # Create corrected route
            corrected_route = {
                "bus_id": f"Route_{i+1}",
                "reference_pattern": ref_route_id,
                "route_type": "one_way",
                "stops": [],
                "total_time_minutes": route["total_time_minutes"],
                "students_served": students,
                "capacity_utilization": route["capacity_utilization"],
                "bus_capacity": route.get("bus_capacity", 50)
            }
            
            # Distribute students across stops (excluding start/end)
            pickup_stops = len(route_stops) - 2  # Exclude start and end
            if pickup_stops > 0:
                students_per_stop = students // pickup_stops
                remaining_students = students % pickup_stops
            else:
                students_per_stop = 0
                remaining_students = 0
            
            # Add stops with student assignments
            for j, stop in enumerate(route_stops):
                if j == 0 or j == len(route_stops) - 1:
                    # Start and end stops - no pickups
                    student_count = 0
                else:
                    # Pickup stops
                    student_count = students_per_stop
                    if j <= remaining_students:
                        student_count += 1
                
                corrected_route["stops"].append({
                    "stop": stop,
                    "students": student_count
                })
            
            corrected_data["routes"].append(corrected_route)
        
        return corrected_data
    
    def save_and_validate(self, corrected_data: Dict):
        """Save corrected routes and validate"""
        # Save to file
        with open('final_corrected_routes.json', 'w') as f:
            json.dump(corrected_data, f, indent=2)
        
        # Validation
        total_students = sum(route["students_served"] for route in corrected_data["routes"])
        all_stops = set()
        
        for route in corrected_data["routes"]:
            for stop_info in route["stops"]:
                all_stops.add(stop_info["stop"])
        
        invalid_stops = all_stops - self.valid_locations
        
        print("✅ Final Corrected Routes Generated")
        print("=" * 50)
        print(f"📊 Total routes: {len(corrected_data['routes'])}")
        print(f"📊 Total students: {total_students}")
        print(f"📊 Unique stops used: {len(all_stops)}")
        print(f"📊 Invalid stops: {len(invalid_stops)}")
        
        if len(invalid_stops) == 0:
            print("🟢 ALL STOPS HAVE VALID COORDINATES!")
        else:
            print(f"🔴 Invalid stops: {invalid_stops}")
        
        print("\n🚌 Route Summary:")
        for route in corrected_data["routes"][:5]:
            stops = [s["stop"] for s in route["stops"]]
            print(f"   {route['bus_id']}: {route['students_served']} students")
            print(f"      {stops[0]} → {stops[1]} → ... → {stops[-1]}")
        
        print(f"\n✅ Saved to: final_corrected_routes.json")
        return len(invalid_stops) == 0

if __name__ == "__main__":
    corrector = FinalRouteCorrector()
    corrected_data = corrector.create_corrected_routes()
    is_valid = corrector.save_and_validate(corrected_data)
