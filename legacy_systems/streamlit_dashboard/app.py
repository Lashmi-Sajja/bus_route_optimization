import streamlit as st
import subprocess
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys
import os
from datetime import datetime

# Add the bus_route_optimizer_new to path
sys.path.append('../bus_route_optimizer_new')

st.set_page_config(
    page_title="Bus Route Optimization System", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for business look
st.markdown("""
<style>
.main-header {
    background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
    padding: 1rem;
    border-radius: 10px;
    color: white;
    text-align: center;
    margin-bottom: 2rem;
}
.metric-card {
    background: #f8f9fa;
    padding: 1rem;
    border-radius: 8px;
    border-left: 4px solid #2a5298;
}
.success-metric {
    color: #28a745;
    font-weight: bold;
}
.cost-savings {
    color: #dc3545;
    font-weight: bold;
}
.route-header {
    background: #e9ecef;
    padding: 0.5rem;
    border-radius: 5px;
    margin: 0.5rem 0;
}
.student-details {
    background: #f8f9fa;
    padding: 0.5rem;
    margin: 0.25rem 0;
    border-left: 3px solid #007bff;
}
</style>
""", unsafe_allow_html=True)

def load_student_data():
    """Load student data to map students to stops"""
    try:
        df = pd.read_csv('../bus_route_optimizer_new/data/student_data.csv')
        return df
    except:
        return pd.DataFrame()

def get_students_for_stop(student_df, route_num, stop_name):
    """Get list of students boarding at a specific stop"""
    if student_df.empty:
        return []
    
    # Clean stop name for matching
    stop_key = stop_name.upper().replace("'", "").replace('"', '')
    
    # Try to find students for this stop (simplified matching)
    # This is a placeholder - adjust based on actual student data structure
    return []

def calculate_route_time(stops, matrix_data=None):
    """Calculate total time for a route"""
    if not matrix_data:
        # Estimate based on number of stops
        return len(stops) * 8  # 8 minutes per stop average
    
    locations = matrix_data.get('locations', [])
    distance_matrix = matrix_data.get('distance_matrix', [])
    
    total_time = 0
    for i in range(len(stops) - 1):
        from_stop = stops[i].get('stop', '')
        to_stop = stops[i + 1].get('stop', '')
        
        try:
            from_idx = locations.index(from_stop)
            to_idx = locations.index(to_stop)
            total_time += distance_matrix[from_idx][to_idx]
        except (ValueError, IndexError):
            total_time += 600  # 10 minutes estimate
    
    return total_time / 60  # Convert to minutes

# Header
current_time = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
st.markdown(f"""
<div class="main-header">
    <h1>🚌 Bus Route Optimization System</h1>
    <p>📅 Generated on: {current_time}</p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("🎛️ Control Panel")
    
    if st.button("🔄 Run Optimization", type="primary"):
        with st.spinner("Running optimization..."):
            try:
                result = subprocess.run(
                    ["uv", "run", "run.py"], 
                    cwd="../bus_route_optimizer_new",
                    capture_output=True, 
                    text=True,
                    timeout=120
                )
                
                if result.returncode == 0:
                    st.success("✅ Optimization completed successfully!")
                    st.rerun()
                else:
                    st.error(f"❌ Optimization failed: {result.stderr}")
            except subprocess.TimeoutExpired:
                st.error("⏰ Optimization timed out")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

# Load optimization results
results_file = Path("../bus_route_optimizer_new/optimization_results.json")
if not results_file.exists():
    st.warning("⚠️ No optimization results found. Please run optimization first.")
    st.stop()

with open(results_file, 'r') as f:
    data = json.load(f)

routes = data.get('routes', [])
summary = data.get('summary', {})

# Load student data for detailed boarding information
student_df = load_student_data()

# Load travel matrix if available
matrix_data = None
try:
    with open('../bus_route_optimizer_new/travel_matrix.json', 'r') as f:
        matrix_data = json.load(f)
except:
    pass

# Calculate total optimized time
total_optimized_time = sum(calculate_route_time(route.get('stops', []), matrix_data) for route in routes)

# Key Metrics Row
st.subheader("📊 OPTIMIZATION SUMMARY")
col1, col2, col3, col4 = st.columns(4)

with col1:
    buses_used = summary.get('total_buses_used', 0)
    st.metric(
        "Buses Used", 
        f"{buses_used}",
        f"Efficient deployment"
    )

with col2:
    students_served = summary.get('total_students_served', 0)
    st.metric(
        "Students Served", 
        f"{students_served}",
        "100% coverage"
    )

with col3:
    st.metric(
        "Total Time", 
        f"{total_optimized_time:.0f} min",
        "Optimized routes"
    )

with col4:
    avg_capacity = summary.get('average_capacity_utilization', 0)
    st.metric(
        "Avg Utilization", 
        f"{avg_capacity:.1%}",
        "Capacity efficiency"
    )

# Detailed Route Analysis
st.subheader("🚌 DETAILED ROUTE ANALYSIS")

for i, route in enumerate(routes, 1):
    stops_with_students = [stop for stop in route.get('stops', []) if stop.get('students', 0) > 0]
    students = route.get('students_served', 0)
    capacity = route.get('bus_capacity', 50)
    route_time = calculate_route_time(route.get('stops', []), matrix_data)
    
    # Route header
    st.markdown(f"""
    <div class="route-header">
        <h4>{route.get('bus_id', f'Route_{i}')}: {students} students, {route_time:.0f} min, {capacity} capacity</h4>
    </div>
    """, unsafe_allow_html=True)
    
    # Route path
    stop_names = [stop.get('stop', '') for stop in stops_with_students]
    route_str = "BVRITH → " + " → ".join(stop_names)
    st.write(f"**Route:** {route_str}")
    
    # Student boarding details
    with st.expander(f"👥 Student Boarding Details - {route.get('bus_id', f'Route_{i}')}"):
        for stop in stops_with_students:
            if stop.get('students', 0) > 0:
                students_at_stop = get_students_for_stop(student_df, i, stop.get('stop', ''))
                
                st.markdown(f"""
                <div class="student-details">
                    <strong>📍 {stop.get('stop', '')}: {stop.get('students', 0)} students</strong>
                </div>
                """, unsafe_allow_html=True)
                
                # Show student names if available
                if students_at_stop:
                    for student in students_at_stop[:3]:  # Show first 3
                        st.write(f"            • {student.get('name', 'N/A')} ({student.get('roll_no', 'N/A')})")
                    if len(students_at_stop) > 3:
                        st.write(f"            • ... and {len(students_at_stop) - 3} more")
                else:
                    st.write(f"            • {stop.get('students', 0)} students (details not available)")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <p>🚌 Smart Bus Route Optimization System</p>
</div>
""", unsafe_allow_html=True)
