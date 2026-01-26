#!/usr/bin/env python3
"""
Generic Bus Route Optimizer
Works with any educational institution - requires only students.csv
"""

import sys
import os
import argparse
import logging
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from generic_config_manager import GenericConfigManager
from generic_route_optimizer import GenericRouteOptimizer

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description='Generic Bus Route Optimizer for Any College')
    parser.add_argument('--students', required=True, help='Path to students.csv file')
    parser.add_argument('--fleet', help='Path to fleet_config.yaml (optional)')
    parser.add_argument('--output', default='output', help='Output directory')
    parser.add_argument('--generate-template', action='store_true', 
                       help='Generate fleet configuration template')
    
    args = parser.parse_args()
    
    logger.info("🚌 Generic Bus Route Optimizer - Universal College System")
    
    try:
        # 1. Load and validate configuration
        logger.info("[1/4] Loading configuration...")
        config_manager = GenericConfigManager(args.students, args.fleet)
        
        if args.generate_template:
            template_file = config_manager.generate_fleet_config_template()
            logger.info(f"✅ Template generated: {template_file}")
            return
        
        if not config_manager.validate_configuration():
            logger.error("❌ Configuration validation failed")
            return
        
        params = config_manager.get_system_parameters()
        logger.info(f"✅ System configured for {params['total_students']} students, "
                   f"{params['total_buses']} buses, {params['unique_pickup_locations']} locations")
        
        # 2. Optimize routes with terminus logic
        logger.info("[2/4] Optimizing routes (depot-to-terminus)...")
        optimizer = GenericRouteOptimizer(config_manager.students_data, config_manager.fleet_config)
        solution = optimizer.optimize_routes()
        
        if not solution:
            logger.error("❌ Route optimization failed")
            return
        
        logger.info(f"✅ Optimization complete! Generated {solution['total_buses_used']} routes")
        
        # 3. Display results
        logger.info("[3/4] Route Summary:")
        for i, route in enumerate(solution['routes']):
            if route['route_sequence']:
                logger.info(f"  Route {i+1}: {route['total_students']} students, "
                           f"{len(route['route_sequence'])} stops, "
                           f"ends at {route['terminus']}")
        
        # 4. Generate reports and visualizations
        logger.info("[4/6] Generating reports...")
        os.makedirs(args.output, exist_ok=True)
        os.makedirs(os.path.join(args.output, 'reports'), exist_ok=True)
        os.makedirs(os.path.join(args.output, 'route_maps'), exist_ok=True)
        
        # Generate CSV reports
        optimizer._generate_reports(solution, args.output)
        
        # 5. Generate route maps
        logger.info("[5/6] Generating route visualizations...")
        optimizer._generate_route_maps(solution, args.output)
        
        # 6. Save summary
        logger.info("[6/6] Saving summary...")
        summary_file = os.path.join(args.output, 'optimization_summary.txt')
        with open(summary_file, 'w') as f:
            f.write("Generic Bus Route Optimization Results\n")
            f.write("=" * 40 + "\n\n")
            f.write(f"Total Students: {params['total_students']}\n")
            f.write(f"Total Buses Used: {solution['total_buses_used']}\n")
            f.write(f"Pickup Locations: {params['unique_pickup_locations']}\n")
            f.write(f"Route Type: {solution['optimization_type']}\n\n")
            
            for i, route in enumerate(solution['routes']):
                if route['route_sequence']:
                    f.write(f"Route {i+1} ({route['bus_id']}):\n")
                    f.write(f"  Students: {route['total_students']}\n")
                    f.write(f"  Terminus: {route['terminus']}\n")
                    f.write(f"  Stops: {' → '.join([stop['stop_name'] for stop in route['route_sequence']])}\n\n")
        
        logger.info(f"✅ Results saved to {args.output}/")
        logger.info("✨ Generic optimization complete! System ready for any college. ✨")
        
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
