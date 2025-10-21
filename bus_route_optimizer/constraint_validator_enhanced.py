"""Enhanced constraint validator with 90-minute and spatial contiguity checks"""
import numpy as np
from geopy.distance import geodesic
import json

class EnhancedConstraintValidator:
    def __init__(self):
        self.MAX_ROUTE_TIME = 90  # minutes
        self.MAX_CROSS_CITY_JUMP = 25  # km - max distance between consecutive stops
        
    def validate_solution(self, solution, coordinates=None):
        """Comprehensive validation with all requirements"""
        errors = []
        
        # 1. Basic constraint validation
        basic_errors = self._validate_basic_constraints(solution)
        errors.extend(basic_errors)
        
        # 2. 90-minute route time validation
        time_errors = self._validate_route_times(solution)
        errors.extend(time_errors)
        
        # 3. Spatial contiguity validation
        if coordinates:
            spatial_errors = self._validate_spatial_contiguity(solution, coordinates)
            errors.extend(spatial_errors)
        
        # 4. Coverage validation
        coverage_errors = self._validate_coverage(solution)
        errors.extend(coverage_errors)
        
        return len(errors) == 0, errors
    
    def _validate_basic_constraints(self, solution):
        """Validate capacity and basic route structure"""
        errors = []
        
        for route in solution['routes']:
            # Check capacity
            if 'capacity_utilization' in route and route['capacity_utilization'] > 1.0:
                errors.append(f"Route {route['bus_id']}: Capacity exceeded ({route['capacity_utilization']:.1%})")
            
            # Check minimum stops
            if len(route['stops']) < 2:
                errors.append(f"Route {route['bus_id']}: Too few stops ({len(route['stops'])})")
        
        return errors
    
    def _validate_route_times(self, solution):
        """Validate 90-minute maximum route time constraint"""
        errors = []
        
        for route in solution['routes']:
            route_time = route.get('total_time_minutes', 0)
            
            if route_time > self.MAX_ROUTE_TIME:
                errors.append(
                    f"Route {route['bus_id']}: Exceeds 90-minute limit "
                    f"({route_time:.1f} minutes > {self.MAX_ROUTE_TIME} minutes)"
                )
        
        return errors
    
    def _validate_spatial_contiguity(self, solution, coordinates):
        """Validate that routes are spatially contiguous (no cross-city jumps)"""
        errors = []
        
        # Create coordinate lookup
        coord_lookup = {loc['name']: (loc['latitude'], loc['longitude']) 
                       for loc in coordinates}
        
        for route in solution['routes']:
            stops = route['stops']
            
            for i in range(len(stops) - 1):
                current_stop = stops[i]['stop']
                next_stop = stops[i + 1]['stop']
                
                if current_stop in coord_lookup and next_stop in coord_lookup:
                    current_coord = coord_lookup[current_stop]
                    next_coord = coord_lookup[next_stop]
                    
                    distance = geodesic(current_coord, next_coord).kilometers
                    
                    if distance > self.MAX_CROSS_CITY_JUMP:
                        errors.append(
                            f"Route {route['bus_id']}: Cross-city jump detected "
                            f"({current_stop} -> {next_stop}: {distance:.1f}km > {self.MAX_CROSS_CITY_JUMP}km)"
                        )
        
        return errors
    
    def _validate_coverage(self, solution):
        """Validate that all students are served"""
        errors = []
        
        total_served = solution['summary'].get('total_students_served', 0)
        
        # This should match your actual total demand
        expected_total = 588  # From requirements
        
        if total_served != expected_total:
            errors.append(
                f"Coverage violation: {total_served} students served, "
                f"expected {expected_total}"
            )
        
        return errors
    
    def generate_validation_report(self, solution, coordinates=None):
        """Generate comprehensive validation report"""
        is_valid, errors = self.validate_solution(solution, coordinates)
        
        report = {
            'validation_status': 'PASS' if is_valid else 'FAIL',
            'total_errors': len(errors),
            'errors': errors,
            'route_analysis': [],
            'summary': {
                'routes_within_time_limit': 0,
                'routes_exceeding_time_limit': 0,
                'spatial_violations': 0,
                'capacity_violations': 0
            }
        }
        
        # Detailed route analysis
        for route in solution['routes']:
            route_time = route.get('total_time_minutes', 0)
            capacity_util = route.get('capacity_utilization', 0)
            
            route_analysis = {
                'bus_id': route['bus_id'],
                'time_minutes': route_time,
                'time_status': 'PASS' if route_time <= self.MAX_ROUTE_TIME else 'FAIL',
                'capacity_utilization': capacity_util,
                'capacity_status': 'PASS' if capacity_util <= 1.0 else 'FAIL',
                'students_served': route.get('students_served', 0),
                'stops_count': len(route['stops'])
            }
            
            report['route_analysis'].append(route_analysis)
            
            # Update summary counters
            if route_time <= self.MAX_ROUTE_TIME:
                report['summary']['routes_within_time_limit'] += 1
            else:
                report['summary']['routes_exceeding_time_limit'] += 1
                
            if capacity_util > 1.0:
                report['summary']['capacity_violations'] += 1
        
        # Count spatial violations
        if coordinates:
            spatial_errors = self._validate_spatial_contiguity(solution, coordinates)
            report['summary']['spatial_violations'] = len(spatial_errors)
        
        return report
    
    def save_validation_report(self, solution, coordinates=None, filename='validation_report.json'):
        """Save validation report to file"""
        report = self.generate_validation_report(solution, coordinates)
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"📋 Validation report saved to {filename}")
        
        # Print summary
        print(f"\n🔍 VALIDATION SUMMARY")
        print(f"Status: {report['validation_status']}")
        print(f"Total Errors: {report['total_errors']}")
        print(f"Routes within 90min: {report['summary']['routes_within_time_limit']}")
        print(f"Routes exceeding 90min: {report['summary']['routes_exceeding_time_limit']}")
        print(f"Spatial violations: {report['summary']['spatial_violations']}")
        print(f"Capacity violations: {report['summary']['capacity_violations']}")
        
        return report
