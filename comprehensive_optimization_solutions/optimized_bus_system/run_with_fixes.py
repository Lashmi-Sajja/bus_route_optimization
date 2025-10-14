#!/usr/bin/env python3
"""
Run Bus Optimizer with Constraint Fixes Applied
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from bus_optimizer.main import main

if __name__ == "__main__":
    print("🔧 Running Bus Optimizer with Constraint Fixes")
    print("=" * 60)
    main()
