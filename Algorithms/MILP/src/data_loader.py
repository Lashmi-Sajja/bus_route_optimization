import pandas as pd
import os

def load_data(data_path):
    """
    Loads bus, stop, and time matrix data from CSV files.

    Args:
        data_path (str): The path to the directory containing the input data.

    Returns:
        dict: A dictionary containing the following DataFrames:
              'buses': DataFrame with bus capacities.
              'stops': DataFrame with stop demands and time windows.
              'time_matrix': DataFrame representing the travel time between stops.
    """
    buses_path = os.path.join(data_path, 'buses.csv')
    stops_path = os.path.join(data_path, 'stops.csv')
    time_matrix_path = os.path.join(data_path, 'time_matrix.csv')

    buses_df = pd.read_csv(buses_path)
    stops_df = pd.read_csv(stops_path)
    time_matrix_df = pd.read_csv(time_matrix_path, index_col=0)

    # Ensure the depot is the first entry in the time matrix
    stop_names = [time_matrix_df.columns[0]] + [col for col in time_matrix_df.columns[1:]]
    time_matrix_df = time_matrix_df.reindex(index=stop_names, columns=stop_names)


    return {
        'buses': buses_df,
        'stops': stops_df,
        'time_matrix': time_matrix_df
    }

if __name__ == '__main__':
    # Example of how to load the data
    # Assumes the script is run from the project root.
    input_data_path = os.path.join('Algorithms', 'MILP', 'data', 'input')
    data = load_data(input_data_path)

    print("--- Buses ---")
    print(data['buses'].head())
    print("\n--- Stops ---")
    print(data['stops'].head())
    print("\n--- Time Matrix (first 5x5) ---")
    print(data['time_matrix'].iloc[:5, :5])
