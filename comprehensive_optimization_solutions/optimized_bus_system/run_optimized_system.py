#!/usr/bin/env python3
"""
Run Optimized Bus System
Integrated: Realistic Time Matrix + Clustering + Greedy Algorithm
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from bus_optimizer.main import main

def run_optimized():
    print("🚀 OPTIMIZED BUS ROUTE SYSTEM")
    print("=" * 50)
    print("Improvements:")
    print("✅ Realistic time matrix (3-6 min vs 10-60 min)")
    print("✅ Demand-based clustering")
    print("✅ Time-constrained greedy algorithm")
    print("✅ Target: 4 minutes per stop")
    print("=" * 50)
    
    main()

if __name__ == "__main__":
    run_optimized()
