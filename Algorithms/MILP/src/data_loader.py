import pandas as pd
import os

def load_data(data_path):
    """
    Loads bus, stop, and time matrix data from CSV files, ensuring the depot is at index 0.

    Args:
        data_path (str): The path to the directory containing the input data.

    Returns:
        dict: A dictionary containing the following DataFrames:
              'buses': DataFrame with bus capacities.
              'stops': DataFrame with stop demands, re-ordered with depot at index 0.
              'time_matrix': DataFrame representing travel time, re-ordered to match stops.
    """
    buses_path = os.path.join(data_path, 'buses.csv')
    stops_path = os.path.join(data_path, 'stops.csv')
    time_matrix_path = os.path.join(data_path, 'time_matrix.csv')

    buses_df = pd.read_csv(buses_path)
    stops_df = pd.read_csv(stops_path)
    time_matrix_df = pd.read_csv(time_matrix_path, index_col=0)

    # --- Reorder data to place the depot at index 0 ---
    depot_name = "College Campus"
    
    # Separate depot from other stops
    depot_row = stops_df[stops_df['stop_name'] == depot_name]
    other_stops = stops_df[stops_df['stop_name'] != depot_name]
    
    # Concatenate with depot at the top and reset index
    stops_df_ordered = pd.concat([depot_row, other_stops]).reset_index(drop=True)
    
    # Get the new, correct order of stop names
    ordered_stop_names = stops_df_ordered['stop_name'].tolist()
    
    # Reorder the time matrix to match the new stop order
    time_matrix_ordered = time_matrix_df.reindex(index=ordered_stop_names, columns=ordered_stop_names)

    return {
        'buses': buses_df,
        'stops': stops_df_ordered,
        'time_matrix': time_matrix_ordered
    }

if __name__ == '__main__':
    # This allows the script to be run directly for testing purposes
    # It assumes the script is run from the project root directory
    input_data_path = os.path.join('Algorithms', 'MILP', 'data', 'input')
    
    try:
        data = load_data(input_data_path)
        print("--- Data Loaded Successfully ---")
        
        print("\n--- Buses ---")
        print(data['buses'].head())
        
        print("\n--- Stops (Depot should be first) ---")
        print(data['stops'].head())
        
        print("\n--- Time Matrix (first 5x5, reordered) ---")
        print(data['time_matrix'].iloc[:5, :5])
        
        print(f"\nDepot is at index 0: {data['stops'].iloc[0]['stop_name'] == 'College Campus'}")

    except FileNotFoundError:
        print(f"Error: Could not find data files in '{input_data_path}'. Please ensure the files exist.")
    except Exception as e:
        print(f"An error occurred: {e}")