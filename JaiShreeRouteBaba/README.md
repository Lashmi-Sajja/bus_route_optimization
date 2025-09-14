# 🚌 Jai Shree Route Baba

> *Blessing every school bus route with optimal paths* 🙏

A Python-based school bus route optimization system that solves the Capacitated Vehicle Routing Problem (CVRP) to efficiently transport students from depot to their stops.

## ✨ What it does

- 🎯 **Smart Route Planning**: Optimizes bus routes to minimize travel time and distance
- 📊 **Capacity Management**: Ensures no bus exceeds its student capacity
- 🗺️ **Real-world Ready**: Uses actual coordinates and travel matrices
- 📈 **Multiple Objectives**: Minimize total time, balance workload, or reduce fleet size

## 🚀 Quick Start

```bash
# Clone and setup
git clone <your-repo>
cd JaiShreeRouteBaba

# Install dependencies with uv
uv sync

# Run the optimizer
python src/main.py
```

## 📁 Project Structure

```
JaiShreeRouteBaba/
├── 🏗️ src/           # Core implementation
├── 📚 docs/          # Problem statement & plans  
├── 🧪 tests/         # Unit tests
├── 📊 foundation/    # Input data (stops, matrices)
├── 📈 output/        # Generated solutions
└── 📝 learningLog/   # Development notes
```

## 🛠️ Tech Stack

- **Python 3.8+** - Core language
- **OR-Tools** - CVRP solver engine
- **uv** - Fast dependency management
- **NumPy & Matplotlib** - Data processing & visualization

## 🎯 Problem Solved

Given:
- 🏫 Central depot (school)
- 🚌 Fleet of buses with capacities
- 🛑 Student stops with demand
- 🗺️ Travel cost matrix

Output:
- ✅ Optimized routes for each bus
- 📊 Performance metrics
- 🎨 Visual route maps

## 🏃‍♂️ Development Status

- [x] Project setup & structure
- [x] Data models design
- [ ] OR-Tools CVRP implementation
- [ ] Route visualization
- [ ] Performance optimization

## 🤝 Contributing

Built with ❤️ for efficient school transportation. Check `docs/` for detailed problem statement and implementation plans.

---
*May all routes be optimal and all students reach safely* 🚌✨
