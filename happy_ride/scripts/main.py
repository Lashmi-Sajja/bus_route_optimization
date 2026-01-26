import logging
import os # This import is needed by Visualizer and Reporter for output directory creation
from src.data_processor import DataProcessor
from src.route_optimizer import RouteOptimizer
from src.student_assigner import StudentAssigner
from src.visualizer import Visualizer
from src.reporter import Reporter
from src.validator import SystemValidator

# Configure basic logging to console
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__) # Use the logger instance

def main():
    """
    Main execution script for the Happy Ride bus route optimization system.
    Optimizes bus routes for BVRIT HYDERABAD College Of Engineering For Women.
    """
    logger.info("🚌 Happy Ride - Bus Route Enhancement System")
    logger.info("📍 BVRIT HYDERABAD College Of Engineering For Women")
    
    try:
        # 1. Load and process data
        logger.info("[1/6] Loading and processing data...")
        data_processor = DataProcessor(data_dir='data')
        optimization_data = data_processor.create_optimization_data()
        summary = data_processor.get_summary_stats()
        logger.info("✅ Data loaded successfully!")
        logger.info(f"   - Total students: {summary['total_students']}")
        logger.info(f"   - Unique pickup stops: {summary['total_unique_stops']}")
        logger.info(f"   - Total buses: {summary['total_buses']}")

        # 2. Optimize routes
        logger.info("[2/6] Optimizing routes...")
        route_optimizer = RouteOptimizer(optimization_data)
        optimized_solution = route_optimizer.optimize_routes()

        if not optimized_solution:
            logger.error("❌ Route optimization failed. Exiting.")
            return

        # 3. Assign students
        logger.info("[3/6] Assigning students to routes...")
        student_assigner = StudentAssigner(optimization_data, optimized_solution)
        assignments, unassigned = student_assigner.assign_students()
        
        if assignments:
            logger.info("✅ Students assigned successfully!")
            # Log a few assignments as a sample
            for assignment in assignments[:5]:
                logger.info(f"   - {assignment['student_name']} -> Bus {assignment['bus_id']}")
        
        if unassigned:
            logger.warning(f"⚠️ Warning: {len(unassigned)} students could not be assigned.")
            # logger.warning(f"   - Unassigned IDs: {unassigned}")

        # 4. Generate visualizations
        logger.info("[4/6] Generating route visualizations...")
        visualizer = Visualizer(optimization_data, optimized_solution)
        visualizer.generate_route_maps()
        
        # 5. Generate reports
        logger.info("[5/6] Generating reports...")
        reporter = Reporter(optimization_data, optimized_solution, assignments)
        reporter.generate_reports()
        
        # 6. Perform system validation
        logger.info("[6/6] Performing system validation...")
        validator = SystemValidator(optimization_data, optimized_solution, assignments)
        validation_passed = validator.run_all_validations()
        
        if validation_passed:
            logger.info("\n✨ Optimization process complete and validated successfully! ✨")
        else:
            logger.error("\n❌ Optimization process completed, but validation failed. Please check errors above. ❌")

    except (FileNotFoundError, ValueError) as e:
        logger.error(f"❌ An error occurred during execution: {e}", exc_info=True)
    except Exception as e:
        logger.error(f"❌ An unexpected error occurred: {e}", exc_info=True)


if __name__ == "__main__":
    main()

