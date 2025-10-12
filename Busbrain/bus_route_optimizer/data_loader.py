
import json
import os

def load_data(file_path):
    """
    Loads the base data for the problem from the unified bus network JSON file.
    """
    print(f"Loading unified network data from: {file_path}")
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Error: Master data file not found at {file_path}")

    with open(file_path, 'r') as f:
        base_data = json.load(f)
    
    print("Base data loaded successfully.")
    return base_data
