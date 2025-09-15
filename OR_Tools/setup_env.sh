#!/bin/bash

echo "🚌 Setting up Bus Optimization Environment..."

# Activate virtual environment
source bus_optimization_env/bin/activate

# Install dependencies
pip install -r requirements.txt

echo "✅ Environment ready!"
echo "📋 To activate manually: source bus_optimization_env/bin/activate"
echo "🏃 To run visualization: python member4_networkx_output.py"
