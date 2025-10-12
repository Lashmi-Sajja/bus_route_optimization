#!/usr/bin/env python3
"""
Person 4: Visualization Integration - Startup Script
Starts the API server and opens the enhanced map
"""

import subprocess
import webbrowser
import time
import os
import sys

def install_requirements():
    """Install required packages"""
    print("📦 Installing requirements...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                  capture_output=True)

def start_api_server():
    """Start the Flask API server"""
    print("🚀 Starting API server...")
    return subprocess.Popen([sys.executable, "api_server.py"])

def open_browser():
    """Open the enhanced map in browser"""
    print("🌐 Opening enhanced map...")
    map_path = os.path.abspath("enhanced_map.html")
    webbrowser.open(f"file://{map_path}")

def main():
    print("=" * 50)
    print("🚌 BVRITH Bus Route Optimization")
    print("Person 4: Visualization Integration")
    print("=" * 50)
    
    # Install requirements
    install_requirements()
    
    # Start API server
    server_process = start_api_server()
    
    # Wait for server to start
    print("⏳ Waiting for server to start...")
    time.sleep(3)
    
    # Open browser
    open_browser()
    
    print("\n✅ Visualization started successfully!")
    print("📍 API Server: http://localhost:5000")
    print("📍 Enhanced Map: opened in browser")
    print("\n🔧 Features available:")
    print("   • Toggle between Current vs Optimized routes")
    print("   • Performance metrics comparison")
    print("   • Real-time data from solver")
    print("   • Interactive route visualization")
    print("\n⚠️  Press Ctrl+C to stop the server")
    
    try:
        server_process.wait()
    except KeyboardInterrupt:
        print("\n🛑 Stopping server...")
        server_process.terminate()
        print("✅ Server stopped")

if __name__ == "__main__":
    main()
