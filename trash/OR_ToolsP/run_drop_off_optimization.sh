#!/bin/bash
# Drop-off Route Optimization - Start at College, End at Last Stop
# Updated approach as per requirements

echo "🚌 Drop-off Route Optimization"
echo "College Campus → Last Stop (No Return Journey)"
echo "=============================================="

# Activate virtual environment
source ../ortools-env/bin/activate

echo "Running drop-off optimization..."
python simple_drop_off.py

echo ""
echo "📊 Results Summary:"
echo "=================="
if [ -f "./data/drop_off_summary.txt" ]; then
    cat ./data/drop_off_summary.txt
fi

echo ""
echo "📁 Generated Files:"
echo "  - data/drop_off_routes.json (Complete solution)"
echo "  - data/drop_off_summary.txt (Summary report)"

echo ""
echo "✅ Drop-off Route Optimization Complete!"
echo "Ready for Member 4 (Visualization) and Member 5 (Integration)"
