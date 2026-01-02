import pytest
from src.student_assigner import StudentAssigner

def test_student_assigner_initialization():
    optimization_data = {
        'students_by_stop': {},
        'all_stops': [],
        'stop_mapping': {}
    }
    optimized_routes = {'routes': {}}
    assigner = StudentAssigner(optimization_data, optimized_routes)
    assert assigner is not None

# Test with a simple scenario
def test_simple_assignment():
    optimization_data = {
        'students_by_stop': {
            'StopA': [{'student_id': 'S1', 'student_name': 'Student1'}],
            'StopB': [{'student_id': 'S2', 'student_name': 'Student2'}],
        },
        'all_stops': ['COLLEGE CAMPUS', 'StopA', 'StopB'],
        'stop_mapping': {'COLLEGE CAMPUS': 0, 'StopA': 1, 'StopB': 2}
    }
    optimized_routes = {
        'routes': {
            0: {'stops': [0, 1, 2, 0], 'distance': 10, 'load': 2, 'capacity': 10}
        }
    }
    
    assigner = StudentAssigner(optimization_data, optimized_routes)
    assignments, unassigned = assigner.assign_students()
    
    assert len(assignments) == 2
    assert len(unassigned) == 0
    
    # Check if students are assigned to the correct bus
    s1_assignment = next(a for a in assignments if a['student_id'] == 'S1')
    s2_assignment = next(a for a in assignments if a['student_id'] == 'S2')
    
    assert s1_assignment['bus_id'] == 0
    assert s1_assignment['pickup_location'] == 'StopA'
    assert s2_assignment['bus_id'] == 0
    assert s2_assignment['pickup_location'] == 'StopB'

# Test with multiple buses
def test_multiple_buses_assignment():
    optimization_data = {
        'students_by_stop': {
            'StopA': [{'student_id': 'S1', 'student_name': 'Student1'}],
            'StopB': [{'student_id': 'S2', 'student_name': 'Student2'}],
            'StopC': [{'student_id': 'S3', 'student_name': 'Student3'}],
        },
        'all_stops': ['COLLEGE CAMPUS', 'StopA', 'StopB', 'StopC'],
        'stop_mapping': {'COLLEGE CAMPUS': 0, 'StopA': 1, 'StopB': 2, 'StopC': 3}
    }
    optimized_routes = {
        'routes': {
            0: {'stops': [0, 1, 0], 'distance': 5, 'load': 1, 'capacity': 5},
            1: {'stops': [0, 2, 3, 0], 'distance': 8, 'load': 2, 'capacity': 5}
        }
    }
    
    assigner = StudentAssigner(optimization_data, optimized_routes)
    assignments, unassigned = assigner.assign_students()
    
    assert len(assignments) == 3
    assert len(unassigned) == 0
    
    s1_assignment = next(a for a in assignments if a['student_id'] == 'S1')
    s2_assignment = next(a for a in assignments if a['student_id'] == 'S2')
    s3_assignment = next(a for a in assignments if a['student_id'] == 'S3')
    
    assert s1_assignment['bus_id'] == 0
    assert s2_assignment['bus_id'] == 1
    assert s3_assignment['bus_id'] == 1

# Test for unassigned students
def test_unassigned_students():
    optimization_data = {
        'students_by_stop': {
            'StopA': [{'student_id': 'S1', 'student_name': 'Student1'}],
            'StopB': [{'student_id': 'S2', 'student_name': 'Student2'}],
            'StopC': [{'student_id': 'S3', 'student_name': 'Student3'}],
        },
        'all_stops': ['COLLEGE CAMPUS', 'StopA', 'StopB'],
        'stop_mapping': {'COLLEGE CAMPUS': 0, 'StopA': 1, 'StopB': 2, 'StopC': 3}
    }
    optimized_routes = {
        'routes': {
            0: {'stops': [0, 1, 0], 'distance': 5, 'load': 1, 'capacity': 5},
            1: {'stops': [0, 2, 0], 'distance': 5, 'load': 1, 'capacity': 5}
        }
    }
    
    assigner = StudentAssigner(optimization_data, optimized_routes)
    assignments, unassigned = assigner.assign_students()
    
    assert len(assignments) == 2
    assert len(unassigned) == 1
    assert 'S3' in unassigned

# Test for duplicate student assignments (should not happen with current logic)
def test_no_duplicate_assignments():
    optimization_data = {
        'students_by_stop': {
            'StopA': [{'student_id': 'S1', 'student_name': 'Student1'}],
        },
        'all_stops': ['COLLEGE CAMPUS', 'StopA'],
        'stop_mapping': {'COLLEGE CAMPUS': 0, 'StopA': 1}
    }
    optimized_routes = {
        'routes': {
            0: {'stops': [0, 1, 0], 'distance': 5, 'load': 1, 'capacity': 5},
            1: {'stops': [0, 1, 0], 'distance': 5, 'load': 1, 'capacity': 5}
        }
    }
    
    assigner = StudentAssigner(optimization_data, optimized_routes)
    assignments, unassigned = assigner.assign_students()
    
    assert len(assignments) == 1
    assert len(unassigned) == 0
    
    s1_assignment = next(a for a in assignments if a['student_id'] == 'S1')
    assert s1_assignment['bus_id'] == 0 # Should be assigned to the first bus it encounters
