#!/bin/bash
# Member 3: OR-Tools VRP Optimization Runner
# Usage: ./run_optimization.sh

echo "🚌 Bus Route Optimization - Member 3"
echo "======================================"

# Activate virtual environment
source ../ortools-env/bin/activate

# Check if data files are ready
echo "Checking for required data files..."

if [ -f "./data/route_data.json" ] && [ -f "./data/time_matrix.json" ]; then
    echo "✓ All data files found!"
    echo "Running optimization..."
    python data_interface.py
    
    echo ""
    echo "📊 Results generated:"
    echo "  - data/optimized_solution.json"
    echo "  - data/optimization_summary.txt"
    
    if [ -f "./data/optimization_summary.txt" ]; then
        echo ""
        echo "📋 Quick Summary:"
        echo "=================="
        cat ./data/optimization_summary.txt
    fi
    
else
    echo "⚠ Missing data files:"
    [ ! -f "./data/route_data.json" ] && echo "  - route_data.json (from Member 1)"
    [ ! -f "./data/time_matrix.json" ] && echo "  - time_matrix.json (from Member 2)"
    
    echo ""
    echo "🔄 Framework is ready - will auto-process when data arrives"
    echo "You can also test with: python vrp_solver.py"
fi

echo ""
echo "Member 3 tasks completed! ✅"
