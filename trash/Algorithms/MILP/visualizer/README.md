# MILP Bus Route Optimization - Visualization Suite

This directory contains multiple visualization tools for analyzing the MILP bus route optimization results.

## 📊 Available Visualizers

### 1. Enhanced Interactive Visualizer (`enhanced_visualizer.py`)
**Features:**
- Interactive Plotly-based route visualization
- Performance metrics dashboard
- Route comparison charts
- Detailed route analysis tables
- Efficiency metrics (students per minute)

**Run:** `streamlit run enhanced_visualizer.py`

### 2. Geographic Route Map (`route_map.py`)
**Features:**
- Interactive Folium map with real coordinates
- Geographic representation of routes in Hyderabad area
- Color-coded route paths
- Stop markers with student load information

**Run:** `streamlit run route_map.py`

### 3. Basic Visualizer (`visualizer_app.py`)
**Features:**
- Simple NetworkX-based graph visualization
- Basic route display
- Legacy support

**Run:** `streamlit run visualizer_app.py`

## 🚀 Quick Start

1. **Install Dependencies:**
```bash
pip install -r requirements.txt
pip install streamlit-folium  # For geographic map
```

2. **Generate Solution Data:**
```bash
cd ../
python src/main_solver.py
```

3. **Run Visualizer:**
```bash
# Enhanced version (recommended)
streamlit run enhanced_visualizer.py

# Geographic map
streamlit run route_map.py
```

## 📈 Visualization Features

### Performance Metrics
- **Total Time**: Sum of all route times
- **Total Students**: Students served across all routes
- **Active Buses**: Number of buses used
- **Average Route Time**: Mean time per route
- **Route Efficiency**: Students per minute ratio

### Interactive Elements
- **Hover Information**: Stop details and student loads
- **Route Filtering**: Toggle routes on/off
- **Zoom/Pan**: Navigate the visualization
- **Data Tables**: Detailed stop-by-stop information

### Chart Types
- **Route Visualization**: Interactive network graph
- **Bar Charts**: Time, load, and efficiency comparisons
- **Geographic Map**: Real-world route representation
- **Data Tables**: Detailed route breakdowns

## 🔧 Customization

### Adding New Coordinates
Edit `STOP_COORDINATES` in `route_map.py` to update stop locations.

### Changing Colors
Modify the `colors` array in any visualizer to customize route colors.

### Adding Metrics
Extend the `create_metrics_dashboard()` function to add new KPIs.

## 📋 Requirements

- streamlit >= 1.28.0
- plotly >= 5.15.0
- pandas >= 2.0.0
- numpy >= 1.24.0
- folium >= 0.14.0 (for geographic map)
- streamlit-folium >= 0.13.0 (for geographic map)

## 🐛 Troubleshooting

**File Not Found Error:**
- Ensure you've run the MILP solver first: `python src/main_solver.py`
- Check that `optimal_routes.json` exists in the `output/` directory

**Import Errors:**
- Install missing packages: `pip install -r requirements.txt`
- For geographic map: `pip install streamlit-folium`

**Layout Issues:**
- Use wide layout: Add `layout="wide"` to `st.set_page_config()`
- Adjust figure sizes in the code if needed
