import pytest
import os
from unittest.mock import patch
from src.visualizer import Visualizer

@pytest.fixture
def optimization_data():
    return {
        'students_by_stop': {
            'StopA': [{'student_id': 'S1', 'student_name': 'Student1'}],
            'StopB': [{'student_id': 'S2', 'student_name': 'Student2'}],
        },
        'all_stops': ['COLLEGE CAMPUS', 'StopA', 'StopB'],
        'stop_mapping': {'COLLEGE CAMPUS': 0, 'StopA': 1, 'StopB': 2}
    }

@pytest.fixture
def optimized_solution():
    return {
        'routes': {
            0: {'stops': [0, 1, 2, 0], 'distance': 10, 'load': 2, 'capacity': 10}
        }
    }

def test_visualizer_initialization(optimization_data, optimized_solution, tmpdir):
    output_dir = str(tmpdir.join("test_maps"))
    visualizer = Visualizer(optimization_data, optimized_solution, output_dir=output_dir)
    assert visualizer is not None
    assert os.path.exists(output_dir)

@patch('src.visualizer.plt')
def test_generate_single_route_map(mock_plt, optimization_data, optimized_solution, tmpdir):
    output_dir = str(tmpdir.join("test_maps"))
    visualizer = Visualizer(optimization_data, optimized_solution, output_dir=output_dir)
    
    bus_id = 0
    route_info = optimized_solution['routes'][bus_id]
    
    visualizer.generate_single_route_map(bus_id, route_info)
    
    mock_plt.figure.assert_called_once()
    mock_plt.title.assert_called_with(f"Bus {bus_id} Route - {route_info['load']} Students")
    
    expected_file_path = os.path.join(output_dir, f"bus_{bus_id}_route.png")
    mock_plt.savefig.assert_called_with(expected_file_path)
    mock_plt.close.assert_called_once()

@patch('src.visualizer.Visualizer.generate_single_route_map')
def test_generate_route_maps(mock_generate_single, optimization_data, optimized_solution, tmpdir):
    output_dir = str(tmpdir.join("test_maps"))
    visualizer = Visualizer(optimization_data, optimized_solution, output_dir=output_dir)
    
    visualizer.generate_route_maps()
    
    # Check that generate_single_route_map was called for each route
    assert mock_generate_single.call_count == len(optimized_solution['routes'])
    
    # Check that it was called with the correct arguments for the first route
    bus_id = 0
    route_info = optimized_solution['routes'][bus_id]
    mock_generate_single.assert_called_with(bus_id, route_info)

# Test with an empty route
@patch('src.visualizer.Visualizer.generate_single_route_map')
def test_generate_route_maps_with_empty_route(mock_generate_single, optimization_data, tmpdir):
    optimized_solution_empty = {
        'routes': {
            0: {'stops': [0, 0], 'distance': 0, 'load': 0, 'capacity': 10}
        }
    }
    
    output_dir = str(tmpdir.join("test_maps"))
    visualizer = Visualizer(optimization_data, optimized_solution_empty, output_dir=output_dir)
    
    visualizer.generate_route_maps()
    
    # Should not be called for empty routes
    assert mock_generate_single.call_count == 0