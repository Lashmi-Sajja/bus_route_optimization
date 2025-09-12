import json
import pandas as pd

class DataLoader:
    """Loads all necessary data from the unified JSON file."""

    def __init__(self, file_path: str):
        """Initializes the DataLoader with the path to the JSON file."""
        self.file_path = file_path
        self.data = self._load_data()

    def _load_data(self) -> dict:
        """Loads the JSON data from the specified file."""
        try:
            with open(self.file_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Error: The file {self.file_path} was not found.")
            return {}
        except json.JSONDecodeError:
            print(f"Error: Could not decode JSON from {self.file_path}.")
            return {}

    def get_network_data(self) -> dict:
        """Returns the core network data including nodes, buses, and the time matrix."""
        if not self.data:
            return {}

        # The JSON file from data_foundation is missing time windows.
        # For a true CVRPTW, this needs to be added. For now, we proceed without it.
        # This is a known limitation noted in the implementation plan.

        return {
            "nodes": self.data.get("nodes", []),
            "buses": self.data.get("buses", []),
            "time_matrix": self.data.get("time_matrix", []),
            "destination_node_id": self.data.get("network_info", {}).get("destination_node_id")
        }

# Example usage:
if __name__ == '__main__':
    # Path relative to the project root
    DATA_FILE_PATH = '../../data_foundation/unified_bus_network.json'
    
    loader = DataLoader(DATA_FILE_PATH)
    network_data = loader.get_network_data()

    if network_data:
        print("Data loaded successfully!")
        print(f"{len(network_data['nodes'])} nodes found.")
        print(f"{len(network_data['buses'])} buses found.")
        print(f"Time matrix dimensions: {len(network_data['time_matrix'])}x{len(network_data['time_matrix'][0]) if network_data['time_matrix'] else 0}")
