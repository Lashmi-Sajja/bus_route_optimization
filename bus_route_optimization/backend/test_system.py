#!/usr/bin/env python3
"""
Quick test script for the Bus Route Optimization System.
This script tests all components and generates sample outputs.
"""

import sys
import os
from pathlib import Path
import time

# Add src directory to path
sys.path.append('src')

try:
    from src.main import BusOptimizationPipeline, run_with_config
    from src.data_loader import DataLoader
    from src.optimization.vrp_solver import BusRouteOptimizer
    from src.solution_parser import SolutionParser
    from src.visualization import RouteVisualizer
    print("✅ All imports successful!")
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure you're running from the project root directory")
    sys.exit(1)

def test_data_loading():
    """Test data loading functionality."""
    print("\n" + "="*50)
    print("TESTING DATA LOADING")
    print("="*50)
    
    try:
        loader = DataLoader("data/raw")
        
        # Test loading each component
        print("Loading buses data...")
        buses = loader.load_buses_data()
        print(f"✅ Loaded {len(buses)} buses")
        
        print("Loading stops data...")
        stops = loader.load_stops_data()
        print(f"✅ Loaded {len(stops)} stops")
        
        print("Loading time matrix...")
        time_matrix = loader.load_time_matrix()
        print(f"✅ Loaded time matrix: {time_matrix.shape}")
        
        # Test validation
        print("Validating data...")
        is_valid = loader.validate_data()
        if is_valid:
            print("✅ Data validation passed")
        else:
            print("⚠️ Data validation issues detected")
        
        # Get problem data
        problem_data = loader.get_problem_data()
        print(f"✅ Problem data prepared:")
        print(f"   - {problem_data['num_buses']} buses")
        print(f"   - {problem_data['num_stops']} stops")
        print(f"   - {sum(s['student_count'] for s in problem_data['stops'])} total students")
        
        return True, problem_data
        
    except Exception as e:
        print(f"❌ Data loading failed: {e}")
        return False, None

def test_optimization(problem_data):
    """Test optimization functionality."""
    print("\n" + "="*50)
    print("TESTING OPTIMIZATION")
    print("="*50)
    
    try:
        print("Creating optimizer...")
        optimizer = BusRouteOptimizer(problem_data)
        print("✅ Optimizer created")
        
        print("Running optimization (30 second limit)...")
        start_time = time.time()
        solution = optimizer.solve()
        optimization_time = time.time() - start_time
        
        if solution:
            print(f"✅ Optimization successful in {optimization_time:.2f} seconds")
            
            summary = solution['summary']
            print(f"   - Buses used: {summary['total_buses_used']}")
            print(f"   - Students transported: {summary['total_students']}")
            print(f"   - Total travel time: {summary['total_travel_time']:.1f} minutes")
            print(f"   - Average utilization: {summary['average_utilization']:.1%}")
            
            return True, solution
        else:
            print("❌ No solution found")
            return False, None
            
    except Exception as e:
        print(f"❌ Optimization failed: {e}")
        return False, None

def test_solution_parsing(solution):
    """Test solution parsing and output generation."""
    print("\n" + "="*50)
    print("TESTING SOLUTION PARSING")
    print("="*50)
    
    try:
        print("Creating solution parser...")
        parser = SolutionParser(solution, "output")
        print("✅ Parser created")
        
        print("Generating JSON output...")
        json_path = parser.save_routes_json()
        print(f"✅ JSON saved: {json_path}")
        
        print("Generating summary report...")
        summary_path = parser.save_summary_report()
        print(f"✅ Summary saved: {summary_path}")
        
        print("Generating Excel report...")
        excel_path = parser.export_to_excel()
        print(f"✅ Excel saved: {excel_path}")
        
        print("Quick summary:")
        parser.print_quick_summary()
        
        return True
        
    except Exception as e:
        print(f"❌ Solution parsing failed: {e}")
        return False

def test_visualization(solution):
    """Test visualization functionality."""
    print("\n" + "="*50)
    print("TESTING VISUALIZATION")
    print("="*50)
    
    try:
        print("Creating visualizer...")
        visualizer = RouteVisualizer(solution, "output")
        print("✅ Visualizer created")
        
        print("Generating route map...")
        map_path = visualizer.create_route_map()
        print(f"✅ Route map saved: {map_path}")
        
        print("Generating utilization chart...")
        chart_path = visualizer.create_utilization_chart()
        print(f"✅ Utilization chart saved: {chart_path}")
        
        print("Generating performance dashboard...")
        dashboard_path = visualizer.create_performance_dashboard()
        print(f"✅ Dashboard saved: {dashboard_path}")
        
        print("Generating static summary plot...")
        plot_path = visualizer.create_static_summary_plot()
        print(f"✅ Summary plot saved: {plot_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Visualization failed: {e}")
        return False

def test_full_pipeline():
    """Test the complete pipeline."""
    print("\n" + "="*50)
    print("TESTING FULL PIPELINE")
    print("="*50)
    
    try:
        print("Creating pipeline...")
        pipeline = BusOptimizationPipeline("data/raw", "output")
        print("✅ Pipeline created")
        
        print("Running full pipeline...")
        success = pipeline.run_full_pipeline(time_limit=30, generate_visualizations=True)
        
        if success:
            print("✅ Full pipeline completed successfully!")
            return True
        else:
            print("❌ Pipeline failed")
            return False
            
    except Exception as e:
        print(f"❌ Pipeline failed: {e}")
        return False

def run_performance_test():
    """Run performance benchmarks."""
    print("\n" + "="*50)
    print("PERFORMANCE BENCHMARKS")
    print("="*50)
    
    try:
        # Test different configurations
        configs = ['quick', 'demo']
        
        for config_name in configs:
            print(f"\nTesting {config_name} configuration...")
            start_time = time.time()
            
            success, solution = run_with_config(config_name)
            
            elapsed_time = time.time() - start_time
            
            if success:
                summary = solution['summary']
                print(f"✅ {config_name.capitalize()} config: {elapsed_time:.2f}s")
                print(f"   Objective: {summary.get('objective_value', 'N/A')}")
                print(f"   Utilization: {summary['average_utilization']:.1%}")
            else:
                print(f"❌ {config_name.capitalize()} config failed")
        
        return True
        
    except Exception as e:
        print(f"❌ Performance test failed: {e}")
        return False

def check_output_files():
    """Check if output files were created."""
    print("\n" + "="*50)
    print("CHECKING OUTPUT FILES")
    print("="*50)
    
    expected_files = [
        "output/routes.json",
        "output/summary.txt", 
        "output/route_details.xlsx",
        "output/route_map.html",
        "output/utilization_chart.html",
        "output/dashboard.html",
        "output/summary_plot.png"
    ]
    
    created_files = []
    missing_files = []
    
    for file_path in expected_files:
        if Path(file_path).exists():
            size = Path(file_path).stat().st_size
            created_files.append(f"✅ {file_path} ({size} bytes)")
        else:
            missing_files.append(f"❌ {file_path}")
    
    print("Created files:")
    for file_info in created_files:
        print(f"  {file_info}")
    
    if missing_files:
        print("\nMissing files:")
        for file_info in missing_files:
            print(f"  {file_info}")
    
    success_rate = len(created_files) / len(expected_files)
    print(f"\nFile creation success rate: {success_rate:.1%}")
    
    return success_rate > 0.7

def main():
    """Main test execution."""
    print("🚌 Bus Route Optimization System - Test Suite")
    print("=" * 60)
    
    # Track test results
    test_results = {}
    start_time = time.time()
    
    # Test 1: Data Loading
    print("\n🔄 Running Test 1: Data Loading...")
    success, problem_data = test_data_loading()
    test_results['Data Loading'] = success
    
    if not success:
        print("❌ Cannot continue without valid data")
        sys.exit(1)
    
    # Test 2: Optimization
    print("\n🔄 Running Test 2: Optimization...")
    success, solution = test_optimization(problem_data)
    test_results['Optimization'] = success
    
    if not success:
        print("❌ Cannot continue without solution")
        sys.exit(1)
    
    # Test 3: Solution Parsing
    print("\n🔄 Running Test 3: Solution Parsing...")
    success = test_solution_parsing(solution)
    test_results['Solution Parsing'] = success
    
    # Test 4: Visualization
    print("\n🔄 Running Test 4: Visualization...")
    success = test_visualization(solution)
    test_results['Visualization'] = success
    
    # Test 5: Full Pipeline
    print("\n🔄 Running Test 5: Full Pipeline...")
    success = test_full_pipeline()
    test_results['Full Pipeline'] = success
    
    # Test 6: Performance
    print("\n🔄 Running Test 6: Performance...")
    success = run_performance_test()
    test_results['Performance'] = success
    
    # Test 7: Output Files
    print("\n🔄 Running Test 7: Output Files...")
    success = check_output_files()
    test_results['Output Files'] = success
    
    # Final Results
    total_time = time.time() - start_time
    
    print("\n" + "="*60)
    print("TEST RESULTS SUMMARY")
    print("="*60)
    
    passed_tests = 0
    total_tests = len(test_results)
    
    for test_name, passed in test_results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {test_name:<20}: {status}")
        if passed:
            passed_tests += 1
    
    success_rate = passed_tests / total_tests
    print(f"\nOverall Success Rate: {success_rate:.1%} ({passed_tests}/{total_tests})")
    print(f"Total Test Time: {total_time:.2f} seconds")
    
    if success_rate >= 0.8:
        print("\n🎉 System is working well! Ready for production use.")
    elif success_rate >= 0.6:
        print("\n⚠️  System mostly working, but check failed tests.")
    else:
        print("\n❌ System has significant issues. Review failed tests.")
    
    print(f"\n📁 Check output files in: ./output/")
    print(f"📋 Check logs in: ./bus_optimization.log")
    
    return success_rate >= 0.6

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n💥 Unexpected error: {e}")
        sys.exit(1)