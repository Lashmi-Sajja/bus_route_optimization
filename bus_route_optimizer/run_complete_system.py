#!/usr/bin/env python3
"""
Complete Bus Optimization System
Unified entry point combining all three projects' strengths
"""

import subprocess
import sys
import webbrowser
import time
import os
from pathlib import Path

def run_solver():
    """Run the core optimization solver"""
    print("🚌 Running Bus Route Optimization...")
    try:
        # Run the solver using uv
        result = subprocess.run(["uv", "run", "python", "-m", "bus_optimizer.main"], 
                              capture_output=True, text=True, cwd=".")
        if result.returncode == 0:
            print("✅ Optimization complete!")
            print(result.stdout)
            return True
        else:
            print(f"❌ Solver failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error running solver: {e}")
        return False

def start_visualization():
    """Start the web visualization server"""
    print("🌐 Starting visualization server...")
    try:
        # Change to visualization directory
        viz_dir = Path("visualization")
        if not viz_dir.exists():
            print("❌ Visualization directory not found")
            return False
        
        # Start API server in background
        server_process = subprocess.Popen([
            sys.executable, "api_server.py"
        ], cwd=viz_dir)
        
        time.sleep(3)  # Wait for server to start
        
        # Open browser to visualization
        webbrowser.open("http://localhost:5000")
        print("✅ Visualization available at http://localhost:5000")
        return True, server_process
    except Exception as e:
        print(f"❌ Visualization failed: {e}")
        return False, None

def main():
    """Run complete system: solver + visualization"""
    print("=" * 60)
    print("🚌 COMPLETE BUS OPTIMIZATION SYSTEM")
    print("=" * 60)
    
    # Step 1: Run optimization
    if not run_solver():
        print("❌ Cannot start visualization without solver results")
        return
    
    # Step 2: Start visualization
    viz_result = start_visualization()
    if isinstance(viz_result, tuple):
        success, server_process = viz_result
        if not success:
            return
    else:
        return
    
    print("\n" + "=" * 60)
    print("✅ SYSTEM READY!")
    print("📊 Optimization results: optimization_results.json")
    print("🌐 Web interface: http://localhost:5000")
    print("📈 Interactive comparison available in browser")
    print("=" * 60)
    
    # Keep running
    try:
        print("\nPress Ctrl+C to stop the system...")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 Stopping system...")
        if server_process:
            server_process.terminate()
        print("System stopped.")

if __name__ == "__main__":
    main()
