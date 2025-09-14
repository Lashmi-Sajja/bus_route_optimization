#!/usr/bin/env python3
"""
Bus Route Optimization Visualizer Launcher
Provides a menu to choose between different visualization options.
"""

import os
import sys
import subprocess

def check_solution_exists():
    """Check if the solution file exists."""
    solution_path = os.path.join(os.path.dirname(__file__), '..', 'output', 'optimal_routes.json')
    return os.path.exists(solution_path)

def run_solver():
    """Run the MILP solver to generate solution data."""
    print("🔄 Running MILP solver to generate solution data...")
    solver_path = os.path.join(os.path.dirname(__file__), '..', 'src', 'main_solver.py')
    try:
        subprocess.run([sys.executable, solver_path], check=True)
        print("✅ Solution generated successfully!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to run solver")
        return False

def launch_visualizer(choice):
    """Launch the selected visualizer."""
    visualizers = {
        '1': 'enhanced_visualizer.py',
        '2': 'route_map.py', 
        '3': 'visualizer_app.py'
    }
    
    if choice in visualizers:
        script = visualizers[choice]
        print(f"🚀 Launching {script}...")
        try:
            subprocess.run(['streamlit', 'run', script], check=True)
        except subprocess.CalledProcessError:
            print("❌ Failed to launch visualizer")
            print("💡 Make sure streamlit is installed: pip install streamlit")
        except FileNotFoundError:
            print("❌ Streamlit not found")
            print("💡 Install streamlit: pip install streamlit")

def main():
    """Main launcher function."""
    print("🚌 Bus Route Optimization - Visualization Launcher")
    print("=" * 50)
    
    # Check if solution exists
    if not check_solution_exists():
        print("⚠️  Solution file not found!")
        response = input("Would you like to run the solver first? (y/n): ").lower()
        if response == 'y':
            if not run_solver():
                print("❌ Cannot proceed without solution data")
                return
        else:
            print("❌ Cannot proceed without solution data")
            return
    else:
        print("✅ Solution data found!")
    
    print("\n📊 Available Visualizers:")
    print("1. Enhanced Interactive Visualizer (Recommended)")
    print("   - Interactive Plotly charts")
    print("   - Performance metrics dashboard")
    print("   - Route comparison analysis")
    
    print("\n2. Geographic Route Map")
    print("   - Interactive map with real coordinates")
    print("   - Geographic representation of routes")
    print("   - Folium-based mapping")
    
    print("\n3. Basic Network Visualizer")
    print("   - Simple NetworkX graph")
    print("   - Basic route visualization")
    print("   - Legacy support")
    
    print("\n0. Exit")
    
    while True:
        choice = input("\nSelect visualizer (0-3): ").strip()
        
        if choice == '0':
            print("👋 Goodbye!")
            break
        elif choice in ['1', '2', '3']:
            launch_visualizer(choice)
            break
        else:
            print("❌ Invalid choice. Please select 0-3.")

if __name__ == '__main__':
    main()
