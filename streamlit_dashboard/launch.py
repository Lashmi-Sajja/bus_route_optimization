#!/usr/bin/env python3
"""
Quick launcher for Bus Route Optimization Dashboard
"""
import subprocess
import sys
import os
from pathlib import Path

def install_requirements():
    """Install required packages"""
    print("📦 Installing requirements...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

def launch_dashboard():
    """Launch the Streamlit dashboard"""
    print("🚀 Launching Bus Route Optimization Dashboard...")
    print("📱 Dashboard will open in your browser at: http://localhost:8501")
    print("🛑 Press Ctrl+C to stop the dashboard")
    
    subprocess.run([
        sys.executable, "-m", "streamlit", "run", "app.py",
        "--server.port", "8501",
        "--server.address", "localhost",
        "--browser.gatherUsageStats", "false"
    ])

if __name__ == "__main__":
    # Check if we're in the right directory
    if not Path("app.py").exists():
        print("❌ Error: Please run this script from the streamlit_dashboard directory")
        sys.exit(1)
    
    # Install requirements if needed
    try:
        import streamlit
        import plotly
    except ImportError:
        install_requirements()
    
    # Launch dashboard
    launch_dashboard()
