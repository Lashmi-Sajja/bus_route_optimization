#!/usr/bin/env python3
"""
Production Deployment Script
Combines all learnings into production-ready system
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path
from datetime import datetime

def create_production_structure():
    """Create clean production directory structure"""
    print("🏗️  Creating production structure...")
    
    prod_dir = Path("production_system")
    prod_dir.mkdir(exist_ok=True)
    
    # Core directories
    (prod_dir / "core").mkdir(exist_ok=True)
    (prod_dir / "data").mkdir(exist_ok=True) 
    (prod_dir / "output").mkdir(exist_ok=True)
    (prod_dir / "annual").mkdir(exist_ok=True)
    (prod_dir / "backup").mkdir(exist_ok=True)
    
    return prod_dir

def copy_proven_components(prod_dir):
    """Copy only proven, working components"""
    print("📋 Copying proven components...")
    
    # Core algorithms (proven to work)
    core_files = [
        "src/bus_optimizer/vrp_solver.py",
        "fast_vrp_solver.py", 
        "optimized_data_loader.py",
        "constraint_validator_enhanced.py"
    ]
    
    # Data management
    data_files = [
        "travel_matrix.json",
        "data/locations_with_coords.csv",
        "data/routeCapacityDistribution",
        "student_data.csv"
    ]
    
    # Output systems
    output_files = [
        "display_with_time.py",
        "master_solver.py",
        "display_master_results.py"
    ]
    
    # Annual management
    annual_files = [
        "config.py",
        "data_validator.py", 
        "demand_calculator.py",
        "run_annual_optimization.py",
        "standardize_data.py",
        "setup_new_year.py"
    ]
    
    # Copy files that exist
    for file_list, target_dir in [
        (core_files, prod_dir / "core"),
        (data_files, prod_dir / "data"), 
        (output_files, prod_dir / "output"),
        (annual_files, prod_dir / "annual")
    ]:
        for file_path in file_list:
            if Path(file_path).exists():
                shutil.copy2(file_path, target_dir)
                print(f"   ✅ {file_path}")
            else:
                print(f"   ⚠️  Missing: {file_path}")

def create_production_runner(prod_dir):
    """Create single production runner script"""
    runner_content = '''#!/usr/bin/env python3
"""
Production Bus Route Optimizer
Single command to run complete optimization
"""

import sys
import json
from pathlib import Path

# Add paths
sys.path.append(str(Path(__file__).parent / "core"))
sys.path.append(str(Path(__file__).parent / "output"))
sys.path.append(str(Path(__file__).parent / "annual"))

def main():
    print("🚌 Production Bus Route Optimization System")
    print("=" * 60)
    
    # Step 1: Run master solver
    try:
        from master_solver import MasterSolver
        solver = MasterSolver()
        solution = solver.solve_all_methods()
        
        if solution:
            solver.save_master_results()
            print("✅ Optimization completed successfully")
        else:
            print("❌ Optimization failed")
            return False
            
    except Exception as e:
        print(f"❌ Solver error: {e}")
        return False
    
    # Step 2: Display results
    try:
        from display_master_results import display_master_results
        display_master_results()
        return True
        
    except Exception as e:
        print(f"❌ Display error: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
'''
    
    runner_file = prod_dir / "run_production.py"
    with open(runner_file, 'w') as f:
        f.write(runner_content)
    
    runner_file.chmod(0o755)  # Make executable
    print(f"   ✅ Created: {runner_file}")

def create_deployment_docs(prod_dir):
    """Create production documentation"""
    docs_content = f'''# Production Bus Route Optimization System

**Deployment Date:** {datetime.now().strftime("%Y-%m-%d %H:%M")}
**Version:** 1.0 (Master Implementation)

## Quick Start

```bash
cd production_system
python run_production.py
```

## System Components

### Core Algorithms
- `core/vrp_solver.py` - OR-Tools CVRP optimization
- `core/fast_vrp_solver.py` - Performance-optimized solver
- `core/optimized_data_loader.py` - Data loading and processing
- `core/constraint_validator_enhanced.py` - Solution validation

### Data Management
- `data/travel_matrix.json` - Pre-computed travel times
- `data/locations_with_coords.csv` - Stop coordinates
- `data/student_data.csv` - Current student assignments
- `data/routeCapacityDistribution` - Bus capacities

### Output System
- `output/master_solver.py` - Multi-method optimization
- `output/display_master_results.py` - Professional results display

### Annual Management
- `annual/config.py` - Year configuration
- `annual/run_annual_optimization.py` - Yearly workflow
- `annual/setup_new_year.py` - New year setup

## Annual Update Process

```bash
# Setup new academic year
python annual/setup_new_year.py 2025

# Update student data
python annual/standardize_data.py new_students.xlsx data/students_2025.csv

# Run optimization
python run_production.py
```

## Performance Targets
- **Students Served:** 588 (100% coverage)
- **Buses Used:** ≤ 15 buses
- **Route Time:** < 90 minutes per route
- **Execution Time:** < 10 minutes total

## Support
- All experimental files archived in `../experimental/`
- Production system uses only proven components
- Complete session history in `../SESSION_REPORT.md`
'''
    
    docs_file = prod_dir / "README.md"
    with open(docs_file, 'w') as f:
        f.write(docs_content)
    
    print(f"   ✅ Created: {docs_file}")

def archive_experimental_files():
    """Archive experimental files"""
    print("📦 Archiving experimental files...")
    
    experimental_dir = Path("experimental_archive")
    experimental_dir.mkdir(exist_ok=True)
    
    # Files to archive (experimental/testing)
    experimental_patterns = [
        "*test*", "*validate*", "*verify*", "*check*", "*fix*",
        "*correct*", "*enhanced*", "*advanced*", "*clustering*",
        "*directional*", "*oneway*", "*geographic*", "*balanced*",
        "create_*", "generate_*", "convert_*", "update_*"
    ]
    
    archived_count = 0
    for pattern in experimental_patterns:
        for file_path in Path(".").glob(pattern):
            if file_path.is_file() and not file_path.name.startswith('.'):
                try:
                    shutil.move(str(file_path), experimental_dir)
                    archived_count += 1
                except:
                    pass
    
    print(f"   📦 Archived {archived_count} experimental files")

def run_production_test(prod_dir):
    """Test production system"""
    print("🧪 Testing production system...")
    
    try:
        result = subprocess.run([
            "python", "run_production.py"
        ], cwd=prod_dir, capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            print("   ✅ Production test successful")
            return True
        else:
            print(f"   ❌ Production test failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"   ❌ Test error: {e}")
        return False

def main():
    """Deploy production system"""
    print("🚀 PRODUCTION DEPLOYMENT")
    print("=" * 50)
    
    # Create production structure
    prod_dir = create_production_structure()
    
    # Copy proven components
    copy_proven_components(prod_dir)
    
    # Create production runner
    create_production_runner(prod_dir)
    
    # Create documentation
    create_deployment_docs(prod_dir)
    
    # Archive experimental files
    archive_experimental_files()
    
    # Test production system
    test_success = run_production_test(prod_dir)
    
    print(f"\n🎯 DEPLOYMENT COMPLETE!")
    print(f"📁 Production system: {prod_dir}/")
    print(f"🚀 Run command: cd {prod_dir} && python run_production.py")
    print(f"📚 Documentation: {prod_dir}/README.md")
    
    if test_success:
        print("✅ Production system tested and ready!")
    else:
        print("⚠️  Production system needs manual testing")
    
    return test_success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
