# Bus Route Optimization System

An intelligent bus route optimization system that dynamically assigns students to buses and generates optimal routes to minimize total travel time while ensuring complete stop coverage and adherence to capacity constraints.

## 🚌 Features

- **Smart Route Optimization**: Uses Google OR-Tools VRP solver for optimal route planning
- **Capacity Management**: Ensures all buses operate within capacity constraints
- **Time Window Compliance**: Respects pickup time windows for each stop
- **Interactive Visualizations**: Generate maps and charts showing optimized routes
- **Multiple Output Formats**: JSON, Excel, and detailed text reports
- **Real-time Monitoring**: Performance metrics and utilization tracking

## 📋 Problem Overview

The system solves a complex Vehicle Routing Problem (VRP) with multiple constraints:

### Hard Constraints (Must be satisfied)
- **Capacity Constraint**: Total students ≤ Bus seating capacity
- **Coverage Constraint**: Every stop must be served by at least one bus
- **Fixed Route Constraint**: Pre-assigned mandatory stops must be included
- **Time Window Constraint**: Pickup times within acceptable ranges

### Soft Constraints (Optimized)
- **Travel Time Minimization**: Reduce total fleet travel time
- **Route Balance**: Distribute workload evenly across buses
- **Student Convenience**: Minimize individual student travel times

## 🛠 Tech Stack

- **Python 3.8+**
- **OR-Tools**: Google's optimization library for VRP solving
- **NetworkX**: Graph algorithms and network analysis
- **Pandas/NumPy**: Data manipulation and numerical computing
- **Folium**: Interactive map visualizations
- **Plotly**: Interactive charts and dashboards
- **Matplotlib**: Static plots and visualizations

## 🚀 Quick Start

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd bus_route_optimization
```

2. Create virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### Basic Usage

1. **Run with default sample data**:
```bash
python src/main.py
```

2. **Run with custom data**:
```bash
python src/main.py --data-dir path/to/your/data --output-dir results
```

3. **Quick test run**:
```bash
python src/main.py --time-limit 30 --no-viz
```

### Input Data Format

Place your data files in the `data/raw/` directory:

#### `buses.csv`
```csv
bus_id,capacity,depot_lat,depot_lon,start_time,end_time,fixed_stops
BUS_001,40,17.4065,78.4772,07:00,09:00,
BUS_002,45,17.4065,78.4772,07:00,09:00,STOP_001
```

#### `stops.csv`
```csv
stop_id,stop_name,latitude,longitude,student_count,early_time,late_time,service_time
STOP_001,School Gate,17.4065,78.4772,15,07:30,08:30,2
STOP_002,Market Square,17.4165,78.4872,12,07:30,08:30,2
```

#### `time_matrix.csv`
```csv
,STOP_001,STOP_002,STOP_003
STOP_001,0,10.5,15.2
STOP_002,10.5,0,8.3
STOP_003,15.2,8.3,0
```

## 📊 Output Files

The system generates comprehensive outputs in the `output/` directory:

### 1. Routes JSON (`routes.json`)
```json
{
  "metadata": {
    "generated_at": "2024-01-15T10:30:00",
    "total_buses": 3,
    "total_students": 120,
    "average_utilization": 0.85
  },
  "routes": [
    {
      "bus_id": "BUS_001",
      "stops": [...],
      "utilization_percentage": 85.5
    }
  ]
}
```

### 2. Interactive Map (`route_map.html`)
- Visual representation of all routes
- Color-coded buses and stops
- Interactive tooltips with details
- Depot and stop markers

### 3. Performance Dashboard (`dashboard.html`)
- Utilization charts
- Travel time distributions
- Summary statistics
- Performance metrics

### 4. Excel Report (`route_details.xlsx`)
- Summary sheet with key metrics
- Detailed route information
- Stop-by-stop breakdown

### 5. Text Summary (`summary.txt`)
- Comprehensive text report
- Performance analysis
- Recommendations for improvement

## 🔧 Advanced Usage

### Command Line Options

```bash
python src/main.py [OPTIONS]

Options:
  --data-dir PATH        Directory containing input data files
  --output-dir PATH      Directory for output files  
  --time-limit INT       Maximum optimization time in seconds
  --no-viz              Skip visualization generation
  --verbose             Enable verbose logging
  --print-solution      Print detailed solution to console
```

### Programmatic Usage

```python
from src.main import BusOptimizationPipeline

# Create pipeline
pipeline = BusOptimizationPipeline(
    data_dir="data/raw",
    output_dir="output"
)

# Run optimization
success = pipeline.run_full_pipeline(
    time_limit=120,
    generate_visualizations=True
)

if success:
    print("Optimization completed!")
    pipeline.print_detailed_solution()
```

### Using Individual Components

```python
from src.data_loader import DataLoader
from src.optimization.vrp_solver import BusRouteOptimizer
from src.visualization import RouteVisualizer

# Load data
loader = DataLoader("data/raw")
problem_data = loader.get_problem_data()

# Solve optimization
optimizer = BusRouteOptimizer(problem_data)
solution = optimizer.solve()

# Create visualizations
visualizer = RouteVisualizer(solution)
visualizer.create_route_map()
```

## 📈 Performance Metrics

The system provides comprehensive performance analysis:

### Key Metrics
- **Total Travel Time**: Sum of all route travel times
- **Bus Utilization**: Percentage of capacity used per bus
- **Coverage Efficiency**: Percentage of stops covered optimally
- **Time Window Compliance**: Adherence to pickup time constraints

### Success Criteria
- ✅ 100% stop coverage
- ✅ 15-20% reduction in total travel time
- ✅ >80% average bus capacity utilization
- ✅ Solutions within computational time limits

## 🔍 Troubleshooting

### Common Issues

1. **No solution found**
   - Check if total bus capacity ≥ total students
   - Verify time windows are reasonable
   - Increase optimization time limit

2. **Data validation errors**
   - Ensure CSV files have correct headers
   - Check for negative values in student counts
   - Verify coordinate formats

3. **Memory issues with large datasets**
   - Reduce time matrix size
   - Use data preprocessing to filter stops
   - Increase system RAM or use cloud computing

### Debugging Mode

```bash
python src/main.py --verbose --time-limit 10 --print-solution
```

## 📚 Technical Details

### Algorithm
- **Primary**: Google OR-Tools Constraint Programming solver
- **Meta-heuristic**: Guided Local Search
- **First Solution**: Path Cheapest Arc heuristic

### Constraints Implementation
- **Capacity**: Vehicle capacity dimension in OR-Tools
- **Time Windows**: Cumulative time constraints
- **Fixed Routes**: Pre-assigned node constraints

### Optimization Objectives
1. **Primary**: Minimize total travel time
2. **Secondary**: Maximize bus utilization
3. **Tertiary**: Balance route workloads

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/new-feature`
3. Commit changes: `git commit -am 'Add new feature'`
4. Push to branch: `git push origin feature/new-feature`
5. Submit pull request

### Development Setup

```bash
# Install development dependencies
pip install -r requirements.txt pytest black flake8

# Run tests
pytest tests/

# Format code
black src/

# Check linting
flake8 src/
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation in `docs/`
- Review troubleshooting section above

## 🚀 Roadmap

### Upcoming Features
- [ ] Real-time traffic integration
- [ ] Multi-objective optimization (cost, time, emissions)
- [ ] Machine learning route prediction
- [ ] Mobile app integration
- [ ] Cloud deployment support
- [ ] Multi-depot support

### Performance Improvements
- [ ] Parallel processing for large datasets
- [ ] Advanced meta-heuristics (Genetic Algorithm)
- [ ] Caching for repeated optimizations
- [ ] GPU acceleration support

---

**Built with ❤️ for efficient transportation management**