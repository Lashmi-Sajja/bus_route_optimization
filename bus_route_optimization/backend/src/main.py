"""
Main execution script for bus route optimization system.
Orchestrates data loading, optimization, and result generation.
"""

import argparse
import logging
import sys
from pathlib import Path
from typing import Optional
import time

# Import local modules
from data_loader import DataLoader
from optimization.vrp_solver import BusRouteOptimizer
from solution_parser import SolutionParser
from visualization import RouteVisualizer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bus_optimization.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class BusOptimizationPipeline:
    """Main pipeline for bus route optimization."""
    
    def __init__(self, data_dir: str = "data/raw", output_dir: str = "output"):
        """
        Initialize the optimization pipeline.
        
        Args:
            data_dir: Path to input data directory
            output_dir: Path to output directory
        """
        self.data_dir = data_dir
        self.output_dir = output_dir
        
        # Initialize components
        self.data_loader = DataLoader(data_dir)
        self.solution = None
        self.optimization_time = 0
        
        # Create output directory
        Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    def load_data(self) -> bool:
        """
        Load all required data files.
        
        Returns:
            True if data loaded successfully, False otherwise
        """
        try:
            logger.info("Loading data files...")
            
            # Load each data component
            self.data_loader.load_buses_data()
            self.data_loader.load_stops_data()
            self.data_loader.load_time_matrix()
            
            # Validate data
            if not self.data_loader.validate_data():
                logger.error("Data validation failed")
                return False
            
            logger.info("Data loaded and validated successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            return False
    
    def optimize_routes(self, time_limit: int = 60) -> bool:
        """
        Run the route optimization algorithm.
        
        Args:
            time_limit: Maximum time for optimization in seconds
            
        Returns:
            True if optimization successful, False otherwise
        """
        try:
            logger.info("Starting route optimization...")
            start_time = time.time()
            
            # Get problem data
            problem_data = self.data_loader.get_problem_data()
            
            # Log problem size
            logger.info(f"Problem size: {problem_data['num_buses']} buses, "
                       f"{problem_data['num_stops']} stops, "
                       f"{sum(stop['student_count'] for stop in problem_data['stops'])} students")
            
            # Create and run optimizer
            optimizer = BusRouteOptimizer(problem_data)
            self.solution = optimizer.solve()
            
            self.optimization_time = time.time() - start_time
            
            if self.solution:
                logger.info(f"Optimization completed successfully in {self.optimization_time:.2f} seconds")
                self._log_solution_summary()
                return True
            else:
                logger.error("No feasible solution found")
                return False
                
        except Exception as e:
            logger.error(f"Error during optimization: {e}")
            return False
    
    def generate_outputs(self, generate_visualizations: bool = True) -> bool:
        """
        Generate all output files and visualizations.
        
        Args:
            generate_visualizations: Whether to create visualizations
            
        Returns:
            True if outputs generated successfully, False otherwise
        """
        try:
            if not self.solution:
                logger.error("No solution available for output generation")
                return False
            
            logger.info("Generating output files...")
            
            # Parse and save solution
            parser = SolutionParser(self.solution, self.output_dir)
            outputs = parser.generate_all_outputs()
            
            logger.info("Generated solution files:")
            for output_type, filepath in outputs.items():
                logger.info(f"  {output_type}: {filepath}")
            
            # Generate visualizations if requested
            if generate_visualizations:
                logger.info("Generating visualizations...")
                visualizer = RouteVisualizer(self.solution, self.output_dir)
                viz_outputs = visualizer.generate_all_visualizations()
                
                logger.info("Generated visualizations:")
                for viz_type, filepath in viz_outputs.items():
                    logger.info(f"  {viz_type}: {filepath}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error generating outputs: {e}")
            return False
    
    def run_full_pipeline(self, time_limit: int = 60, generate_visualizations: bool = True) -> bool:
        """
        Execute the complete optimization pipeline.
        
        Args:
            time_limit: Maximum time for optimization in seconds
            generate_visualizations: Whether to create visualizations
            
        Returns:
            True if pipeline completed successfully, False otherwise
        """
        logger.info("="*80)
        logger.info("STARTING BUS ROUTE OPTIMIZATION PIPELINE")
        logger.info("="*80)
        
        # Step 1: Load data
        if not self.load_data():
            logger.error("Pipeline failed at data loading stage")
            return False
        
        # Step 2: Optimize routes
        if not self.optimize_routes(time_limit):
            logger.error("Pipeline failed at optimization stage")
            return False
        
        # Step 3: Generate outputs
        if not self.generate_outputs(generate_visualizations):
            logger.error("Pipeline failed at output generation stage")
            return False
        
        logger.info("="*80)
        logger.info("PIPELINE COMPLETED SUCCESSFULLY")
        logger.info(f"Total execution time: {self.optimization_time:.2f} seconds")
        logger.info(f"Output files saved to: {self.output_dir}")
        logger.info("="*80)
        
        return True
    
    def _log_solution_summary(self):
        """Log a summary of the optimization solution."""
        if not self.solution:
            return
        
        summary = self.solution['summary']
        active_routes = [r for r in self.solution['routes'] if r['stops']]
        
        logger.info("OPTIMIZATION RESULTS SUMMARY:")
        logger.info(f"  Buses used: {summary['total_buses_used']} out of {len(self.solution['routes'])}")
        logger.info(f"  Students transported: {summary['total_students']}")
        logger.info(f"  Total travel time: {summary['total_travel_time']:.2f} minutes")
        logger.info(f"  Average utilization: {summary['average_utilization']:.1%}")
        
        if active_routes:
            utilizations = [r['utilization'] for r in active_routes]
            logger.info(f"  Utilization range: {min(utilizations):.1%} - {max(utilizations):.1%}")
            high_util_count = len([u for u in utilizations if u > 0.8])
            logger.info(f"  Routes above 80% utilization: {high_util_count}/{len(active_routes)}")
    
    def print_detailed_solution(self):
        """Print detailed solution information."""
        if not self.solution:
            print("No solution available")
            return
        
        optimizer = BusRouteOptimizer(self.data_loader.get_problem_data())
        optimizer.print_solution(self.solution)


def main():
    """Main entry point with command-line interface."""
    parser = argparse.ArgumentParser(
        description="Bus Route Optimization System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                                    # Run with default settings
  python main.py --data-dir data/raw --time-limit 120  # Custom data and time limit
  python main.py --no-viz                          # Skip visualizations
  python main.py --output-dir results              # Custom output directory
        """
    )
    
    parser.add_argument(
        "--data-dir", 
        default="data/raw",
        help="Directory containing input data files (default: data/raw)"
    )
    
    parser.add_argument(
        "--output-dir",
        default="output", 
        help="Directory for output files (default: output)"
    )
    
    parser.add_argument(
        "--time-limit",
        type=int,
        default=60,
        help="Maximum optimization time in seconds (default: 60)"
    )
    
    parser.add_argument(
        "--no-viz",
        action="store_true",
        help="Skip visualization generation"
    )
    
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    parser.add_argument(
        "--print-solution",
        action="store_true",
        help="Print detailed solution to console"
    )
    
    args = parser.parse_args()
    
    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Create and run pipeline
    pipeline = BusOptimizationPipeline(
        data_dir=args.data_dir,
        output_dir=args.output_dir
    )
    
    # Execute pipeline
    success = pipeline.run_full_pipeline(
        time_limit=args.time_limit,
        generate_visualizations=not args.no_viz
    )
    
    if success:
        if args.print_solution:
            pipeline.print_detailed_solution()
        
        print(f"\n✅ Optimization completed successfully!")
        print(f"📁 Check output files in: {args.output_dir}")
        print(f"⏱️  Optimization time: {pipeline.optimization_time:.2f} seconds")
        
        if pipeline.solution:
            summary = pipeline.solution['summary']
            print(f"🚌 Buses used: {summary['total_buses_used']}")
            print(f"👥 Students: {summary['total_students']}")
            print(f"📊 Average utilization: {summary['average_utilization']:.1%}")
        
        sys.exit(0)
    else:
        print("\n❌ Optimization failed!")
        print("📋 Check the log file 'bus_optimization.log' for details")
        sys.exit(1)


# Configuration for different optimization scenarios
class OptimizationConfig:
    """Configuration presets for different optimization scenarios."""
    
    @staticmethod
    def get_quick_config():
        """Configuration for quick testing/debugging."""
        return {
            'time_limit': 10,
            'generate_visualizations': False,
            'log_level': logging.DEBUG
        }
    
    @staticmethod
    def get_production_config():
        """Configuration for production runs."""
        return {
            'time_limit': 300,  # 5 minutes
            'generate_visualizations': True,
            'log_level': logging.INFO
        }
    
    @staticmethod
    def get_demo_config():
        """Configuration for demonstrations."""
        return {
            'time_limit': 60,
            'generate_visualizations': True,
            'log_level': logging.INFO
        }


def run_with_config(config_name: str = "demo"):
    """
    Run optimization with predefined configuration.
    
    Args:
        config_name: Name of configuration preset ('quick', 'production', 'demo')
    """
    configs = {
        'quick': OptimizationConfig.get_quick_config(),
        'production': OptimizationConfig.get_production_config(),
        'demo': OptimizationConfig.get_demo_config()
    }
    
    if config_name not in configs:
        raise ValueError(f"Unknown config: {config_name}. Available: {list(configs.keys())}")
    
    config = configs[config_name]
    
    # Set logging level
    logging.getLogger().setLevel(config['log_level'])
    
    # Create and run pipeline
    pipeline = BusOptimizationPipeline()
    success = pipeline.run_full_pipeline(
        time_limit=config['time_limit'],
        generate_visualizations=config['generate_visualizations']
    )
    
    return success, pipeline.solution


if __name__ == "__main__":
    main()