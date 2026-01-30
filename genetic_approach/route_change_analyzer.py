import pandas as pd
from pathlib import Path
import sys
sys.path.append('happy_ride/src')
from data_processor import DataProcessor

class RouteChangeAnalyzer:
    def __init__(self, smart_results_dir: str = "smart_optimized_routes"):
        self.results_dir = Path(smart_results_dir)
        self.data_processor = DataProcessor("happy_ride/data")
        self.existing_routes = self.data_processor.load_existing_routes()
        self.students_df = self.data_processor.load_student_data()
        self.stop_students = self.students_df['pickup_location'].value_counts().to_dict()
    
    def create_comparison_report(self):
        """Create detailed comparison between original and optimized routes"""
        
        # Create main comparison file
        comparison_file = Path("Route_Changes_Summary.txt")
        with open(comparison_file, 'w') as f:
            f.write("BUS ROUTE OPTIMIZATION - DETAILED CHANGES REPORT\n")
            f.write("=" * 60 + "\n\n")
            
            total_stops_before = 0
            total_stops_after = 0
            total_students_affected = 0
            
            for route_id in sorted(self.existing_routes.keys()):
                original_stops = self.existing_routes[route_id]
                
                # Read optimized route from file
                route_file = self.results_dir / f"Smart_Route_{route_id}.txt"
                if not route_file.exists():
                    continue
                
                optimized_stops, removed_stops, reassignments = self._parse_route_file(route_file)
                
                total_stops_before += len(original_stops)
                total_stops_after += len(optimized_stops)
                
                f.write(f"ROUTE {route_id}\n")
                f.write("-" * 20 + "\n")
                f.write(f"Original stops: {len(original_stops)}\n")
                f.write(f"Optimized stops: {len(optimized_stops)}\n")
                f.write(f"Stops removed: {len(removed_stops)}\n")
                f.write(f"Students reassigned: {len(reassignments)}\n\n")
                
                # Show what was removed
                if removed_stops:
                    f.write("REMOVED STOPS:\n")
                    for stop in removed_stops:
                        students = self.stop_students.get(stop, 0)
                        f.write(f"  ✗ {stop} ({students} students)\n")
                        total_students_affected += students
                    f.write("\n")
                
                # Show what was kept
                f.write("KEPT STOPS:\n")
                for stop in optimized_stops:
                    students = self.stop_students.get(stop, 0)
                    f.write(f"  ✓ {stop} ({students} students)\n")
                f.write("\n")
                
                # Show reassignments
                if reassignments:
                    f.write("STUDENT REASSIGNMENTS:\n")
                    for reassignment in reassignments:
                        f.write(f"  → {reassignment}\n")
                    f.write("\n")
                
                f.write("-" * 60 + "\n\n")
            
            # Summary
            f.write("OVERALL SUMMARY\n")
            f.write("=" * 20 + "\n")
            f.write(f"Total stops before: {total_stops_before}\n")
            f.write(f"Total stops after: {total_stops_after}\n")
            f.write(f"Stops eliminated: {total_stops_before - total_stops_after}\n")
            f.write(f"Students affected by changes: {total_students_affected}\n")
            f.write(f"Efficiency improvement: {((total_stops_before - total_stops_after) / total_stops_before) * 100:.1f}%\n")
        
        # Create route-by-route comparison CSV
        self._create_csv_comparison()
        
        print(f"📊 Detailed comparison report created:")
        print(f"   - Route_Changes_Summary.txt (detailed text report)")
        print(f"   - Route_Comparison.csv (spreadsheet format)")
    
    def _parse_route_file(self, route_file: Path):
        """Parse optimized route file to extract changes"""
        optimized_stops = []
        removed_stops = []
        reassignments = []
        
        with open(route_file, 'r') as f:
            content = f.read()
        
        # Extract optimized stops
        if "OPTIMIZED ROUTE:" in content:
            lines = content.split("OPTIMIZED ROUTE:")[1].split("REMOVED STOPS:")[0].strip().split('\n')
            for line in lines:
                if line.strip() and '. ' in line:
                    stop = line.split('. ')[1].split(' (')[0]
                    optimized_stops.append(stop)
        
        # Extract removed stops
        if "REMOVED STOPS:" in content:
            lines = content.split("REMOVED STOPS:")[1].split("REASSIGNMENTS:")[0].strip().split('\n')
            for line in lines:
                if line.strip() and line.startswith('- '):
                    stop = line.split('- ')[1].split(' (')[0]
                    removed_stops.append(stop)
        
        # Extract reassignments
        if "REASSIGNMENTS:" in content:
            lines = content.split("REASSIGNMENTS:")[1].strip().split('\n')
            for line in lines:
                if line.strip() and line.startswith('- '):
                    reassignments.append(line.strip()[2:])
        
        return optimized_stops, removed_stops, reassignments
    
    def _create_csv_comparison(self):
        """Create CSV comparison for easy analysis"""
        comparison_data = []
        
        for route_id in sorted(self.existing_routes.keys()):
            original_stops = self.existing_routes[route_id]
            
            route_file = self.results_dir / f"Smart_Route_{route_id}.txt"
            if not route_file.exists():
                continue
            
            optimized_stops, removed_stops, reassignments = self._parse_route_file(route_file)
            
            original_students = sum(self.stop_students.get(stop, 0) for stop in original_stops)
            optimized_students = sum(self.stop_students.get(stop, 0) for stop in optimized_stops)
            
            comparison_data.append({
                'Route_ID': route_id,
                'Original_Stops': len(original_stops),
                'Optimized_Stops': len(optimized_stops),
                'Stops_Removed': len(removed_stops),
                'Original_Students': original_students,
                'Optimized_Students': optimized_students,
                'Students_Reassigned': len(reassignments),
                'Efficiency_Gain': f"{((len(original_stops) - len(optimized_stops)) / len(original_stops)) * 100:.1f}%",
                'Route_Preserved': f"{(len(optimized_stops) / len(original_stops)) * 100:.1f}%"
            })
        
        df = pd.DataFrame(comparison_data)
        df.to_csv('Route_Comparison.csv', index=False)
        
        return df

if __name__ == "__main__":
    analyzer = RouteChangeAnalyzer()
    analyzer.create_comparison_report()
    
    # Also create a quick summary table
    print("\n" + "="*60)
    print("QUICK SUMMARY - ROUTE CHANGES")
    print("="*60)
    
    df = pd.read_csv('Route_Comparison.csv')
    print(df.to_string(index=False))
    
    print(f"\n📁 Files created:")
    print(f"   - Route_Changes_Summary.txt")
    print(f"   - Route_Comparison.csv")
    print(f"   - Individual route files in smart_optimized_routes/")
