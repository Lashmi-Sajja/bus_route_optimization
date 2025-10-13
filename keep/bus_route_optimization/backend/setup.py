#!/usr/bin/env python3
"""
Setup script for Bus Route Optimization System.
Creates directories, installs dependencies, and prepares sample data.
"""

import os
import sys
import subprocess
from pathlib import Path

def create_directories():
    """Create necessary directories."""
    directories = [
        "data/raw",
        "data/processed", 
        "output",
        "logs",
        ".venv"
    ]
    
    print("Creating directory structure...")
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"  ✅ {directory}")
    
    return True

def install_dependencies():
    """Install Python dependencies."""
    print("\nInstalling dependencies...")
    
    try:
        # Check if virtual environment exists
        venv_path = Path(".venv")
        if not venv_path.exists():
            print("Creating virtual environment...")
            subprocess.run([sys.executable, "-m", "venv", ".venv"], check=True)
        
        # Get the correct pip path for the virtual environment
        if os.name == 'nt':  # Windows
            pip_path = venv_path / "Scripts" / "pip"
            python_path = venv_path / "Scripts" / "python"
        else:  # Unix/Linux/macOS
            pip_path = venv_path / "bin" / "pip"
            python_path = venv_path / "bin" / "python"
        
        # Install dependencies
        if Path("requirements.txt").exists():
            print("Installing from requirements.txt...")
            subprocess.run([str(pip_path), "install", "-r", "requirements.txt"], check=True)
            print("  ✅ Dependencies installed")
        else:
            print("Installing core dependencies manually...")
            core_deps = [
                "ortools>=9.7.2996",
                "networkx>=3.1", 
                "numpy>=1.24.3",
                "pandas>=2.0.3",
                "matplotlib>=3.7.1",
                "folium>=0.14.0",
                "plotly>=5.15.0",
                "scipy>=1.11.1",
                "jupyter>=1.0.0"
            ]
            
            for dep in core_deps:
                print(f"  Installing {dep}...")
                subprocess.run([str(pip_path), "install", dep], check=True)
            
            print("  ✅ Core dependencies installed")
        
        return True, str(python_path)
        
    except subprocess.CalledProcessError as e:
        print(f"  ❌ Failed to install dependencies: {e}")
        return False, None
    except Exception as e:
        print(f"  ❌ Error during installation: {e}")
        return False, None

def create_sample_data():
    """Create sample data files if they don't exist."""
    print("\nCreating sample data...")
    
    try:
        # Import after we've potentially installed dependencies
        sys.path.append('src')
        from src.data_loader import DataLoader
        
        # This will automatically create sample data if files don't exist
        loader = DataLoader("data/raw")
        loader.load_buses_data()
        loader.load_stops_data() 
        loader.load_time_matrix()
        
        print("  ✅ Sample data created in data/raw/")
        return True
        
    except Exception as e:
        print(f"  ❌ Failed to create sample data: {e}")
        return False

def run_basic_test(python_path):
    """Run a basic test to verify installation."""
    print("\nRunning basic functionality test...")
    
    try:
        # Test imports
        test_script = """
import sys
sys.path.append('src')

try:
    from src.data_loader import DataLoader
    from src.optimization.vrp_solver import BusRouteOptimizer
    print("✅ All core modules imported successfully")
    
    # Quick data test
    loader = DataLoader('data/raw')
    problem_data = loader.get_problem_data()
    print(f"✅ Data loaded: {problem_data['num_buses']} buses, {problem_data['num_stops']} stops")
    
    print("✅ Basic test passed!")
except Exception as e:
    print(f"❌ Test failed: {e}")
    sys.exit(1)
"""
        
        # Write test script to temporary file
        with open("temp_test.py", "w") as f:
            f.write(test_script)
        
        # Run test
        result = subprocess.run([python_path, "temp_test.py"], 
                              capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print(result.stdout)
            print("  ✅ Basic test passed")
            success = True
        else:
            print(f"  ❌ Test failed: {result.stderr}")
            success = False
        
        # Cleanup
        if Path("temp_test.py").exists():
            Path("temp_test.py").unlink()
        
        return success
        
    except Exception as e:
        print(f"  ❌ Test execution failed: {e}")
        return False

def print_usage_instructions(python_path):
    """Print usage instructions."""
    print("\n" + "="*60)
    print("SETUP COMPLETED SUCCESSFULLY! 🎉")
    print("="*60)
    
    print(f"\nTo use the system:")
    print(f"1. Activate virtual environment:")
    if os.name == 'nt':
        print(f"   .venv\\Scripts\\activate")
    else:
        print(f"   source .venv/bin/activate")
    
    print(f"\n2. Run the optimization:")
    print(f"   python src/main.py")
    
    print(f"\n3. Or run comprehensive tests:")
    print(f"   python test_system.py")
    
    print(f"\n4. For Jupyter notebook exploration:")
    print(f"   jupyter notebook notebooks/01_data_exploration.ipynb")
    
    print(f"\nQuick commands:")
    print(f"  • Quick test:     python src/main.py --time-limit 30 --no-viz")
    print(f"  • Full run:       python src/main.py --time-limit 120")
    print(f"  • Custom data:    python src/main.py --data-dir your_data/")
    print(f"  • Help:           python src/main.py --help")
    
    print(f"\nFiles created:")
    print(f"  📁 data/raw/          - Input data files")
    print(f"  📁 output/            - Results and visualizations")
    print(f"  📋 bus_optimization.log - Execution logs")
    
    print(f"\nFor more information, see README.md")
    print("="*60)

def main():
    """Main setup function."""
    print("🚌 Bus Route Optimization System - Setup")
    print("="*50)
    
    # Step 1: Create directories
    if not create_directories():
        print("❌ Setup failed at directory creation")
        return False
    
    # Step 2: Install dependencies
    deps_success, python_path = install_dependencies()
    if not deps_success:
        print("❌ Setup failed at dependency installation")
        return False
    
    # Step 3: Create sample data
    if not create_sample_data():
        print("⚠️  Setup completed but sample data creation failed")
        print("    You can still use the system with your own data")
        return True
    
    # Step 4: Basic test
    if not run_basic_test(python_path):
        print("⚠️  Setup completed but basic test failed")
        print("    Check the installation and try running manually")
        return True
    
    # Step 5: Print instructions
    print_usage_instructions(python_path)
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️  Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n💥 Setup failed with error: {e}")
        sys.exit(1)