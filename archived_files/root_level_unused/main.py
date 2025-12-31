#!/usr/bin/env python3
"""
Bus Route Optimization - Simple Working Version
Focuses on the working bus_optimizer module only
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    """Run the working bus optimization system"""
    print("🚌 Bus Route Optimization System - Simple Version")
    print("=" * 60)
    
    # Change to bus_optimizer directory
    bus_optimizer_dir = Path(__file__).parent / "bus_optimizer"
    
    if not bus_optimizer_dir.exists():
        print("❌ Error: bus_optimizer directory not found!")
        return 1
    
    print("📍 Using bus_optimizer module (the working one)")
    print("🔄 Running optimization...")
    
    try:
        # Run the working bus optimizer
        result = subprocess.run(
            ["uv", "run", "python", "-m", "bus_optimizer.main"],
            cwd=bus_optimizer_dir,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("✅ Success!")
            print(result.stdout)
        else:
            print("❌ Failed:")
            print(result.stderr)
            return result.returncode
            
    except Exception as e:
        print(f"❌ Error running optimization: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
