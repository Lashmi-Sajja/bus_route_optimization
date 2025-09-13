import pandas as pd

def analyze_student_routes():
    # Load student data
    df = pd.read_csv('student_data.csv')
    print(f"Total students: {len(df)}")
    
    # Group by route and count students
    route_stats = df.groupby('route').agg({
        'sl_no': 'count',
        'halt': lambda x: list(x.unique())
    }).rename(columns={'sl_no': 'student_count'})
    
    # Sort by route number
    route_stats = route_stats.sort_index()
    
    # Create summary
    total_routes = len(route_stats)
    total_students = route_stats['student_count'].sum()
    avg_students_per_route = total_students / total_routes
    
    # Generate output
    output_lines = [
        f"Bus Route Analysis Summary",
        f"=" * 40,
        f"Total Routes: {total_routes}",
        f"Total Students: {total_students}",
        f"Average Students per Route: {avg_students_per_route:.1f}",
        f"",
        f"Route Details:",
        f"-" * 40
    ]
    
    for route_num, data in route_stats.iterrows():
        student_count = data['student_count']
        halts = data['halt']
        halt_count = len(halts)
        
        output_lines.append(f"Route {route_num:2d}: {student_count:3d} students, {halt_count:2d} stops")
        
        # Show first few stops for reference
        if halt_count <= 3:
            stops_str = ", ".join(halts)
        else:
            stops_str = ", ".join(halts[:3]) + f", ... (+{halt_count-3} more)"
        
        output_lines.append(f"         Stops: {stops_str}")
        output_lines.append("")
    
    # Save to file
    with open('route_analysis.txt', 'w') as f:
        f.write('\n'.join(output_lines))
    
    # Also create CSV for easy processing
    route_summary = route_stats.copy()
    route_summary['halt_count'] = route_summary['halt'].apply(len)
    route_summary['halt_list'] = route_summary['halt'].apply(lambda x: '; '.join(x))
    route_summary = route_summary.drop('halt', axis=1)
    route_summary.to_csv('route_summary.csv')
    
    print(f"Analysis saved to route_analysis.txt and route_summary.csv")
    print(f"\nQuick Summary:")
    print(f"Routes: {total_routes}, Students: {total_students}, Avg: {avg_students_per_route:.1f} students/route")

if __name__ == "__main__":
    analyze_student_routes()
