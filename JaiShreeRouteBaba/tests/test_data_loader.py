import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from utils.data_loader import DataLoader


def test_load_stops():
    loader = DataLoader()
    stops = loader.load_stops()
    
    assert len(stops) > 0, "Should load at least one stop"
    assert all(stop.demand >= 0 for stop in stops), "All demands should be non-negative"
    print(f"✓ Loaded {len(stops)} stops successfully")


def test_load_distance_matrix():
    loader = DataLoader()
    matrix = loader.load_distance_matrix()
    
    assert len(matrix) > 0, "Distance matrix should not be empty"
    assert len(matrix) == len(matrix[0]), "Distance matrix should be square"
    print(f"✓ Loaded {len(matrix)}x{len(matrix[0])} distance matrix")


def test_create_fleet():
    loader = DataLoader()
    buses = loader.create_fleet(5)
    
    assert len(buses) == 5, "Should create exactly 5 buses"
    assert all(bus.capacity > 0 for bus in buses), "All buses should have positive capacity"
    print(f"✓ Created fleet of {len(buses)} buses")


if __name__ == "__main__":
    test_load_stops()
    test_load_distance_matrix()
    test_create_fleet()
    print("All tests passed!")
