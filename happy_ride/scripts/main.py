#!/usr/bin/env python3
"""
Main execution script for Happy Ride bus route optimization system.
"""
from src.data_processor import DataProcessor
from src.route_optimizer import RouteOptimizer
from src.student_assigner import StudentAssigner
from src.visualizer import Visualizer
from src.reporter import Reporter
from src.validator import SystemValidator


def main():
    """
    Main execution script for the Happy Ride bus route optimization system.
    """
    print("🚌 Happy Ride - Bus Route Enhancement System")
    
    try:
        # 1. Load and process data
        print("\n[1/4] Loading and processing data...")
        data_processor = DataProcessor(data_dir='data')
        optimization_data = data_processor.create_optimization_data()
        summary = data_processor.get_summary_stats()
        print("✅ Data loaded successfully!")
        print(f"   - Total students: {summary['total_students']}")
        print(f"   - Unique pickup stops: {summary['total_unique_stops']}")
        print(f"   - Total buses: {summary['total_buses']}")

        # 2. Optimize routes
        print("\n[2/4] Optimizing routes...")
        route_optimizer = RouteOptimizer(optimization_data)
        optimized_solution = route_optimizer.optimize_routes()

        if not optimized_solution:
            print("❌ Route optimization failed. Exiting.")
            return

        # 3. Assign students
        print("\n[3/4] Assigning students to routes...")
        student_assigner = StudentAssigner(optimization_data, optimized_solution)
        assignments, unassigned = student_assigner.assign_students()
        
        if assignments:
            print("✅ Students assigned successfully!")
            # Optionally, print a few assignments as a sample
            for assignment in assignments[:5]:
                print(f"   - {assignment['student_name']} -> Bus {assignment['bus_id']}")
        
        if unassigned:
            print(f"⚠️ Warning: {len(unassigned)} students could not be assigned.")
            # print(f"   - Unassigned IDs: {unassigned}")

        # 4. Generate visualizations
        print("\n[4/5] Generating route visualizations...")
        visualizer = Visualizer(optimization_data, optimized_solution)
        visualizer.generate_route_maps()
        
        # 5. Generate reports
        print("\n[5/5] Generating reports...")
        reporter = Reporter(optimization_data, optimized_solution, assignments)
        reporter.generate_reports()
        
        # 6. Perform system validation
        print("\n[6/6] Performing system validation...")
        validator = SystemValidator(optimization_data, optimized_solution, assignments)
        validation_passed = validator.run_all_validations()
        
        if validation_passed:
            print("\n✨ Optimization process complete and validated successfully! ✨")
        else:
            print("\n❌ Optimization process completed, but validation failed. Please check errors above. ❌")

    except (FileNotFoundError, ValueError) as e:
        print(f"\n❌ An error occurred: {e}")
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")


if __name__ == "__main__":
    main()
