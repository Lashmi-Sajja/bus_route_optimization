"""Enhanced output formatter for CSV, GeoJSON and compliance reporting"""
import json
import csv
import pandas as pd
from datetime import datetime, timedelta

class EnhancedOutputFormatter:
    def __init__(self):
        self.depot_coords = (17.5543, 78.3635)  # BVRITH/Bachupally
        
    def export_csv_routes(self, solution, coordinates, filename='final_routes.csv'):
        """Export routes in required CSV format with ETA calculations"""
        routes_data = []
        
        coord_lookup = {loc['name']: (loc['latitude'], loc['longitude']) 
                       for loc in coordinates}
        
        for route in solution['routes']:
            current_time = datetime.now().replace(hour=7, minute=0, second=0)  # 7 AM start
            
            for i, stop_info in enumerate(route['stops']):
                stop_name = stop_info['stop']
                students = stop_info['students']
                
                # Calculate ETA (simplified - would use real travel times)
                if i > 0:
                    # Add travel time between stops (simplified calculation)
                    current_time += timedelta(minutes=5)  # Average 5 min between stops
                
                routes_data.append({
                    'bus_id': route['bus_id'],
                    'route_sequence': i + 1,
                    'stop_name': stop_name,
                    'latitude': coord_lookup.get(stop_name, (0, 0))[0],
                    'longitude': coord_lookup.get(stop_name, (0, 0))[1],
                    'students_pickup': students,
                    'estimated_arrival': current_time.strftime('%H:%M:%S'),
                    'route_total_time_min': route['total_time_minutes'],
                    'route_total_distance_km': route.get('total_distance_km', 0),
                    'capacity_utilization': route['capacity_utilization']
                })
        
        # Save to CSV
        df = pd.DataFrame(routes_data)
        df.to_csv(filename, index=False)
        print(f"📄 CSV routes exported to {filename}")
        
        return df
    
    def export_geojson_routes(self, solution, coordinates, filename='routes.geojson'):
        """Export routes as GeoJSON for mapping"""
        coord_lookup = {loc['name']: (loc['latitude'], loc['longitude']) 
                       for loc in coordinates}
        
        features = []
        
        # Add route lines
        for route in solution['routes']:
            route_coords = []
            
            for stop_info in route['stops']:
                stop_name = stop_info['stop']
                if stop_name in coord_lookup:
                    lat, lon = coord_lookup[stop_name]
                    route_coords.append([lon, lat])  # GeoJSON uses [lon, lat]
            
            if len(route_coords) > 1:
                feature = {
                    "type": "Feature",
                    "geometry": {
                        "type": "LineString",
                        "coordinates": route_coords
                    },
                    "properties": {
                        "bus_id": route['bus_id'],
                        "students_served": route['students_served'],
                        "total_time_minutes": route['total_time_minutes'],
                        "capacity_utilization": route['capacity_utilization'],
                        "stops_count": len(route['stops'])
                    }
                }
                features.append(feature)
        
        # Add stop points
        for route in solution['routes']:
            for i, stop_info in enumerate(route['stops']):
                stop_name = stop_info['stop']
                if stop_name in coord_lookup:
                    lat, lon = coord_lookup[stop_name]
                    
                    feature = {
                        "type": "Feature",
                        "geometry": {
                            "type": "Point",
                            "coordinates": [lon, lat]
                        },
                        "properties": {
                            "stop_name": stop_name,
                            "bus_id": route['bus_id'],
                            "students": stop_info['students'],
                            "sequence": i + 1,
                            "stop_type": "depot" if i == 0 else "pickup"
                        }
                    }
                    features.append(feature)
        
        geojson = {
            "type": "FeatureCollection",
            "features": features
        }
        
        with open(filename, 'w') as f:
            json.dump(geojson, f, indent=2)
        
        print(f"🗺️  GeoJSON routes exported to {filename}")
        return geojson
    
    def generate_compliance_report(self, solution, validation_report, filename='compliance_report.json'):
        """Generate comprehensive compliance report"""
        
        compliance_report = {
            "report_metadata": {
                "generated_at": datetime.now().isoformat(),
                "total_students": 588,
                "total_stops": len(set(stop['stop'] for route in solution['routes'] for stop in route['stops'])),
                "total_buses_available": 15,
                "max_route_time_minutes": 90
            },
            "compliance_status": {
                "overall_status": validation_report['validation_status'],
                "students_served": solution['summary']['total_students_served'],
                "coverage_percentage": (solution['summary']['total_students_served'] / 588) * 100,
                "buses_used": solution['summary']['total_buses_used'],
                "fleet_utilization": (solution['summary']['total_buses_used'] / 15) * 100
            },
            "constraint_compliance": {
                "time_constraint_90min": {
                    "routes_compliant": validation_report['summary']['routes_within_time_limit'],
                    "routes_violating": validation_report['summary']['routes_exceeding_time_limit'],
                    "compliance_rate": (validation_report['summary']['routes_within_time_limit'] / max(1, len(solution['routes']))) * 100
                },
                "capacity_constraint": {
                    "routes_compliant": len(solution['routes']) - validation_report['summary']['capacity_violations'],
                    "routes_violating": validation_report['summary']['capacity_violations'],
                    "compliance_rate": ((len(solution['routes']) - validation_report['summary']['capacity_violations']) / max(1, len(solution['routes']))) * 100
                },
                "spatial_contiguity": {
                    "violations_detected": validation_report['summary']['spatial_violations'],
                    "compliance_status": "PASS" if validation_report['summary']['spatial_violations'] == 0 else "FAIL"
                }
            },
            "route_details": validation_report['route_analysis'],
            "violations": validation_report['errors'],
            "recommendations": self._generate_recommendations(validation_report)
        }
        
        with open(filename, 'w') as f:
            json.dump(compliance_report, f, indent=2)
        
        print(f"📊 Compliance report saved to {filename}")
        
        # Print executive summary
        print(f"\n📋 COMPLIANCE EXECUTIVE SUMMARY")
        print(f"Overall Status: {compliance_report['compliance_status']['overall_status']}")
        print(f"Students Served: {compliance_report['compliance_status']['students_served']}/588 ({compliance_report['compliance_status']['coverage_percentage']:.1f}%)")
        print(f"90-min Compliance: {compliance_report['constraint_compliance']['time_constraint_90min']['compliance_rate']:.1f}%")
        print(f"Capacity Compliance: {compliance_report['constraint_compliance']['capacity_constraint']['compliance_rate']:.1f}%")
        print(f"Spatial Violations: {compliance_report['constraint_compliance']['spatial_contiguity']['violations_detected']}")
        
        return compliance_report
    
    def _generate_recommendations(self, validation_report):
        """Generate actionable recommendations based on violations"""
        recommendations = []
        
        if validation_report['summary']['routes_exceeding_time_limit'] > 0:
            recommendations.append({
                "issue": "Routes exceeding 90-minute limit",
                "recommendation": "Split long routes or remove distant stops",
                "priority": "HIGH"
            })
        
        if validation_report['summary']['capacity_violations'] > 0:
            recommendations.append({
                "issue": "Capacity violations detected",
                "recommendation": "Redistribute students or add additional buses",
                "priority": "HIGH"
            })
        
        if validation_report['summary']['spatial_violations'] > 0:
            recommendations.append({
                "issue": "Cross-city jumps detected",
                "recommendation": "Implement spatial clustering before route optimization",
                "priority": "MEDIUM"
            })
        
        return recommendations
    
    def export_all_formats(self, solution, coordinates, validation_report):
        """Export all required formats"""
        print("📤 Exporting all compliance formats...")
        
        # Export CSV
        csv_df = self.export_csv_routes(solution, coordinates)
        
        # Export GeoJSON
        geojson_data = self.export_geojson_routes(solution, coordinates)
        
        # Generate compliance report
        compliance_report = self.generate_compliance_report(solution, validation_report)
        
        print("✅ All formats exported successfully")
        
        return {
            'csv_data': csv_df,
            'geojson_data': geojson_data,
            'compliance_report': compliance_report
        }
