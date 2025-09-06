"""
Solution parser and formatter for bus route optimization results.
"""

import json
from pathlib import Path
from typing import Dict, List, Any
import pandas as pd
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class SolutionParser:
    """Parse and format optimization solutions for various outputs."""
    
    def __init__(self, solution: Dict, output_dir: str = "output"):
        """
        Initialize with solution data.
        
        Args:
            solution: Solution dictionary from the optimizer
            output_dir: Directory to save output files
        """
        self.solution = solution
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def save_routes_json(self, filename: str = "routes.json") -> str:
        """
        Save routes in JSON format for easy consumption by other systems.
        
        Args:
            filename: Name of the output JSON file
            
        Returns:
            Path to the saved file
        """
        output_path = self.output_dir / filename
        
        # Create a clean JSON structure
        json_output = {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "total_buses": self.solution['summary']['total_buses_used'],
                "total_students": self.solution['summary']['total_students'],
                "total_travel_time_minutes": self.solution['summary']['total_travel_time'],
                "average_utilization": self.solution['summary']['average_utilization']
            },
            "routes": []
        }
        
        for route in self.solution['routes']:
            if not route['stops']:  # Skip empty routes
                continue
                
            route_data = {
                "bus_id": route['bus_id'],
                "bus_capacity": route['capacity'],
                "total_students": route['total_students'],
                "utilization_percentage": round(route['utilization'] * 100, 2),
                "total_time_minutes": round(route['total_time'], 2),
                "stops": []
            }
            
            for i, stop in enumerate(route['stops']):
                stop_data = {
                    "sequence": i + 1,
                    "stop_id": stop['stop_id'],
                    "stop_name": stop['stop_name'],
                    "students_count": stop['students'],
                    "estimated_arrival_minutes": round(stop['arrival_time'], 1),
                    "estimated_arrival_time": self._minutes_to_time_string(stop['arrival_time']),
                    "coordinates": {
                        "latitude": stop['latitude'],
                        "longitude": stop['longitude']
                    }
                }
                route_data["stops"].append(stop_data)
            
            json_output["routes"].append(route_data)
        
        # Save to file
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(json_output, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Routes saved to {output_path}")
        return str(output_path)
    
    def save_summary_report(self, filename: str = "summary.txt") -> str:
        """
        Save a detailed text summary of the optimization results.
        
        Args:
            filename: Name of the output text file
            
        Returns:
            Path to the saved file
        """
        output_path = self.output_dir / filename
        
        report_lines = []
        report_lines.append("BUS ROUTE OPTIMIZATION SUMMARY REPORT")
        report_lines.append("=" * 80)
        report_lines.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        
        # Overall statistics
        summary = self.solution['summary']
        report_lines.append("OVERALL STATISTICS")
        report_lines.append("-" * 40)
        report_lines.append(f"Total buses available: {len([r for r in self.solution['routes']])}")
        report_lines.append(f"Buses actually used: {summary['total_buses_used']}")
        report_lines.append(f"Total students transported: {summary['total_students']}")
        report_lines.append(f"Total fleet travel time: {summary['total_travel_time']:.2f} minutes")
        report_lines.append(f"Average bus utilization: {summary['average_utilization']:.2%}")
        report_lines.append("")
        
        # Route details
        report_lines.append("DETAILED ROUTE INFORMATION")
        report_lines.append("-" * 40)
        
        active_routes = [r for r in self.solution['routes'] if r['stops']]
        
        for i, route in enumerate(active_routes, 1):
            report_lines.append(f"\nROUTE #{i}: {route['bus_id']}")
            report_lines.append(f"  Bus Capacity: {route['capacity']} students")
            report_lines.append(f"  Students Assigned: {route['total_students']} students")
            report_lines.append(f"  Utilization Rate: {route['utilization']:.2%}")
            report_lines.append(f"  Total Travel Time: {route['total_time']:.2f} minutes")
            report_lines.append(f"  Number of Stops: {len(route['stops'])}")
            
            report_lines.append("  Stop Sequence:")
            for j, stop in enumerate(route['stops'], 1):
                arrival_time = self._minutes_to_time_string(stop['arrival_time'])
                report_lines.append(f"    {j:2d}. {stop['stop_name']:20s} "
                                  f"({stop['students']:2d} students) - ETA: {arrival_time}")
            
            if i < len(active_routes):
                report_lines.append("")
        
        # Performance metrics
        report_lines.append("\nPERFORMANCE METRICS")
        report_lines.append("-" * 40)
        total_capacity = sum(route['capacity'] for route in self.solution['routes'])
        unused_capacity = total_capacity - summary['total_students']
        
        report_lines.append(f"Total fleet capacity: {total_capacity} students")
        report_lines.append(f"Unused capacity: {unused_capacity} students")
        report_lines.append(f"Fleet efficiency: {(summary['total_students']/total_capacity)*100:.1f}%")
        
        if active_routes:
            avg_route_time = sum(r['total_time'] for r in active_routes) / len(active_routes)
            min_utilization = min(r['utilization'] for r in active_routes)
            max_utilization = max(r['utilization'] for r in active_routes)
            
            report_lines.append(f"Average route time: {avg_route_time:.2f} minutes")
            report_lines.append(f"Utilization range: {min_utilization:.1%} - {max_utilization:.1%}")
        
        # Recommendations
        report_lines.append("\nRECOMMENDations")
        report_lines.append("-" * 40)
        
        low_util_routes = [r for r in active_routes if r['utilization'] < 0.6]
        if low_util_routes:
            report_lines.append(f"• {len(low_util_routes)} route(s) have utilization below 60%")
            report_lines.append("  Consider redistributing students or reducing bus count")
        
        high_util_routes = [r for r in active_routes if r['utilization'] > 0.95]
        if high_util_routes:
            report_lines.append(f"• {len(high_util_routes)} route(s) are near capacity (>95%)")
            report_lines.append("  Consider adding buffer capacity or splitting routes")
        
        long_routes = [r for r in active_routes if r['total_time'] > 45]
        if long_routes:
            report_lines.append(f"• {len(long_routes)} route(s) exceed 45 minutes")
            report_lines.append("  Consider route optimization or additional buses")
        
        report_lines.append("\nEnd of Report")
        
        # Save to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))
        
        logger.info(f"Summary report saved to {output_path}")
        return str(output_path)
    
    def export_to_excel(self, filename: str = "route_details.xlsx") -> str:
        """
        Export solution to Excel format with multiple sheets.
        
        Args:
            filename: Name of the output Excel file
            
        Returns:
            Path to the saved file
        """
        output_path = self.output_dir / filename
        
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            # Summary sheet
            summary_data = {
                'Metric': [
                    'Total Buses Available',
                    'Buses Used',
                    'Total Students',
                    'Total Travel Time (min)',
                    'Average Utilization (%)',
                    'Fleet Efficiency (%)'
                ],
                'Value': [
                    len(self.solution['routes']),
                    self.solution['summary']['total_buses_used'],
                    self.solution['summary']['total_students'],
                    round(self.solution['summary']['total_travel_time'], 2),
                    round(self.solution['summary']['average_utilization'] * 100, 2),
                    round((self.solution['summary']['total_students'] / 
                          sum(r['capacity'] for r in self.solution['routes'])) * 100, 2)
                ]
            }
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Routes sheet
            routes_data = []
            for route in self.solution['routes']:
                if route['stops']:
                    routes_data.append({
                        'Bus_ID': route['bus_id'],
                        'Capacity': route['capacity'],
                        'Students_Assigned': route['total_students'],
                        'Utilization_%': round(route['utilization'] * 100, 2),
                        'Travel_Time_min': round(route['total_time'], 2),
                        'Number_of_Stops': len(route['stops'])
                    })
            
            if routes_data:
                routes_df = pd.DataFrame(routes_data)
                routes_df.to_excel(writer, sheet_name='Routes', index=False)
            
            # Detailed stops sheet
            stops_data = []
            for route in self.solution['routes']:
                if route['stops']:
                    for i, stop in enumerate(route['stops'], 1):
                        stops_data.append({
                            'Bus_ID': route['bus_id'],
                            'Stop_Sequence': i,
                            'Stop_ID': stop['stop_id'],
                            'Stop_Name': stop['stop_name'],
                            'Students': stop['students'],
                            'Arrival_Time_min': round(stop['arrival_time'], 1),
                            'Arrival_Time': self._minutes_to_time_string(stop['arrival_time']),
                            'Latitude': stop['latitude'],
                            'Longitude': stop['longitude']
                        })
            
            if stops_data:
                stops_df = pd.DataFrame(stops_data)
                stops_df.to_excel(writer, sheet_name='Stop_Details', index=False)
        
        logger.info(f"Excel file saved to {output_path}")
        return str(output_path)
    
    def get_route_coordinates(self) -> List[Dict]:
        """
        Extract route coordinates for mapping visualization.
        
        Returns:
            List of route data with coordinates
        """
        routes_with_coords = []
        
        for route in self.solution['routes']:
            if not route['stops']:
                continue
                
            route_coords = {
                'bus_id': route['bus_id'],
                'utilization': route['utilization'],
                'total_students': route['total_students'],
                'coordinates': []
            }
            
            for stop in route['stops']:
                route_coords['coordinates'].append({
                    'lat': stop['latitude'],
                    'lng': stop['longitude'],
                    'name': stop['stop_name'],
                    'students': stop['students'],
                    'stop_id': stop['stop_id']
                })
            
            routes_with_coords.append(route_coords)
        
        return routes_with_coords
    
    def _minutes_to_time_string(self, minutes: float, base_hour: int = 7) -> str:
        """
        Convert minutes from start to time string.
        
        Args:
            minutes: Minutes from start time
            base_hour: Base hour (default 7 AM)
            
        Returns:
            Time string in HH:MM format
        """
        total_minutes = int(minutes) + (base_hour * 60)
        hours = total_minutes // 60
        mins = total_minutes % 60
        return f"{hours:02d}:{mins:02d}"
    
    def generate_all_outputs(self) -> Dict[str, str]:
        """
        Generate all output formats.
        
        Returns:
            Dictionary mapping format names to file paths
        """
        outputs = {}
        
        try:
            outputs['json'] = self.save_routes_json()
            outputs['summary'] = self.save_summary_report()
            outputs['excel'] = self.export_to_excel()
            
            logger.info("All output formats generated successfully")
            return outputs
            
        except Exception as e:
            logger.error(f"Error generating outputs: {e}")
            raise
    
    def print_quick_summary(self):
        """Print a quick summary to console."""
        print("\n" + "="*60)
        print("QUICK OPTIMIZATION SUMMARY")
        print("="*60)
        
        summary = self.solution['summary']
        print(f"Buses used: {summary['total_buses_used']}")
        print(f"Students transported: {summary['total_students']}")
        print(f"Total travel time: {summary['total_travel_time']:.1f} minutes")
        print(f"Average utilization: {summary['average_utilization']:.1%}")
        
        active_routes = [r for r in self.solution['routes'] if r['stops']]
        if active_routes:
            print(f"\nRoute utilization range: "
                  f"{min(r['utilization'] for r in active_routes):.1%} - "
                  f"{max(r['utilization'] for r in active_routes):.1%}")
        
        print("="*60)


def main():
    """Test the solution parser with sample data."""
    # Sample solution data for testing
    sample_solution = {
        'routes': [
            {
                'bus_id': 'BUS_001',
                'capacity': 40,
                'stops': [
                    {
                        'stop_id': 'STOP_001',
                        'stop_name': 'School Gate',
                        'students': 15,
                        'arrival_time': 10.5,
                        'latitude': 17.4065,
                        'longitude': 78.4772
                    },
                    {
                        'stop_id': 'STOP_002',
                        'stop_name': 'Market Square',
                        'students': 12,
                        'arrival_time': 20.3,
                        'latitude': 17.4165,
                        'longitude': 78.4872
                    }
                ],
                'total_students': 27,
                'total_time': 35.5,
                'utilization': 0.675
            }
        ],
        'summary': {
            'total_buses_used': 1,
            'total_students': 27,
            'total_travel_time': 35.5,
            'average_utilization': 0.675
        }
    }
    
    # Test the parser
    parser = SolutionParser(sample_solution)
    parser.print_quick_summary()
    
    # Generate all outputs
    outputs = parser.generate_all_outputs()
    print(f"\nGenerated outputs:")
    for format_name, path in outputs.items():
        print(f"  {format_name}: {path}")


if __name__ == "__main__":
    main()