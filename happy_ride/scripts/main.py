import logging
from src.data_processor import DataProcessor
from src.route_optimizer import RouteOptimizer
from src.student_assigner import StudentAssigner
from src.visualizer import Visualizer
from src.reporter import Reporter
from src.validator import SystemValidator

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    """
    Main execution script for the Happy Ride bus route optimization system.
    """
    logging.info("🚌 Happy Ride - Bus Route Enhancement System")
    
    try:
        # 1. Load and process data
        logging.info("[1/6] Loading and processing data...")
        data_processor = DataProcessor(data_dir='data')
        optimization_data = data_processor.create_optimization_data()
        summary = data_processor.get_summary_stats()
        logging.info("✅ Data loaded successfully!")
        logging.info(f"   - Total students: {summary['total_students']}")
        logging.info(f"   - Unique pickup stops: {summary['total_unique_stops']}")
        logging.info(f"   - Total buses: {summary['total_buses']}")

        # 2. Optimize routes
        logging.info("[2/6] Optimizing routes...")
        route_optimizer = RouteOptimizer(optimization_data)
        optimized_solution = route_optimizer.optimize_routes()

        if not optimized_solution:
            logging.error("❌ Route optimization failed. Exiting.")
            return

        # 3. Assign students
        logging.info("[3/6] Assigning students to routes...")
        student_assigner = StudentAssigner(optimization_data, optimized_solution)
        assignments, unassigned = student_assigner.assign_students()
        
        if assignments:
            logging.info("✅ Students assigned successfully!")
            # Optionally, log a few assignments as a sample
            for assignment in assignments[:5]:
                logging.info(f"   - {assignment['student_name']} -> Bus {assignment['bus_id']}")
        
        if unassigned:
            logging.warning(f"⚠️ Warning: {len(unassigned)} students could not be assigned.")
            # logging.warning(f"   - Unassigned IDs: {unassigned}")

        # 4. Generate visualizations
        logging.info("[4/6] Generating route visualizations...")
        visualizer = Visualizer(optimization_data, optimized_solution)
        visualizer.generate_route_maps()
        
        # 5. Generate reports
        logging.info("[5/6] Generating reports...")
        reporter = Reporter(optimization_data, optimized_solution, assignments)
        reporter.generate_reports()
        
        # 6. Perform system validation
        logging.info("[6/6] Performing system validation...")
        validator = SystemValidator(optimization_data, optimized_solution, assignments)
        validation_passed = validator.run_all_validations()
        
        if validation_passed:
            logging.info("\n✨ Optimization process complete and validated successfully! ✨")
        else:
            logging.error("\n❌ Optimization process completed, but validation failed. Please check errors above. ❌")

    except (FileNotFoundError, ValueError) as e:
        logging.error(f"❌ An error occurred during execution: {e}", exc_info=True)
    except Exception as e:
        logging.error(f"❌ An unexpected error occurred: {e}", exc_info=True)

