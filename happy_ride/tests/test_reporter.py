import pytest
import os
import json
import pandas as pd
from src.reporter import Reporter

@pytest.fixture
def optimization_data():
    return {
        'stop_mapping': {'COLLEGE CAMPUS': 0, 'StopA': 1, 'StopB': 2}
    }

@pytest.fixture
def optimized_solution():
    return {
        'routes': {
            0: {'stops': [0, 1, 2, 0], 'distance': 10, 'load': 2, 'capacity': 10}
        }
    }

@pytest.fixture
def student_assignments():
    return [
        {'student_id': 'S1', 'student_name': 'Student1', 'pickup_location': 'StopA', 'bus_id': 0},
        {'student_id': 'S2', 'student_name': 'Student2', 'pickup_location': 'StopB', 'bus_id': 0}
    ]

def test_reporter_initialization(optimization_data, optimized_solution, student_assignments, tmpdir):
    output_dir = str(tmpdir.join("test_reports"))
    reporter = Reporter(optimization_data, optimized_solution, student_assignments, output_dir=output_dir)
    assert reporter is not None
    assert os.path.exists(output_dir)

def test_generate_student_assignments_csv(optimization_data, optimized_solution, student_assignments, tmpdir):
    output_dir = str(tmpdir.join("test_reports"))
    reporter = Reporter(optimization_data, optimized_solution, student_assignments, output_dir=output_dir)
    
    reporter.generate_student_assignments_csv()
    
    file_path = os.path.join(output_dir, "student_assignments.csv")
    assert os.path.exists(file_path)
    
    df = pd.read_csv(file_path)
    assert len(df) == 2
    assert df['student_id'].tolist() == ['S1', 'S2']

def test_generate_route_summary_csv(optimization_data, optimized_solution, student_assignments, tmpdir):
    output_dir = str(tmpdir.join("test_reports"))
    reporter = Reporter(optimization_data, optimized_solution, student_assignments, output_dir=output_dir)
    
    reporter.generate_route_summary_csv()
    
    file_path = os.path.join(output_dir, "route_summary.csv")
    assert os.path.exists(file_path)
    
    df = pd.read_csv(file_path)
    assert len(df) == 1
    assert df['bus_id'].iloc[0] == 0
    assert df['num_students'].iloc[0] == 2
    assert df['capacity_usage_percent'].iloc[0] == 20.0

def test_generate_optimized_routes_json(optimization_data, optimized_solution, student_assignments, tmpdir):
    output_dir = str(tmpdir.join("test_reports"))
    reporter = Reporter(optimization_data, optimized_solution, student_assignments, output_dir=output_dir)
    
    reporter.generate_optimized_routes_json()
    
    file_path = os.path.join(output_dir, "optimized_routes.json")
    assert os.path.exists(file_path)
    
    with open(file_path, 'r') as f:
        data = json.load(f)
    
    assert '0' in data
    route_data = data['0']
    assert route_data['num_students'] == 2
    
    stop_a_details = next(s for s in route_data['stops'] if s['stop_name'] == 'StopA')
    assert len(stop_a_details['students']) == 1
    assert stop_a_details['students'][0]['student_id'] == 'S1'
