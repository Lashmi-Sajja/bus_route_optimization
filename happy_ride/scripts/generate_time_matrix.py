
import pandas as pd
import json
import glob
from datetime import datetime

def calculate_time_matrix(file_path):
    """
    Calculates the time matrix for a single route from a CSV file.
    """
    try:
        with open(file_path, 'r') as f:
            first_line = f.readline()
        
        header = 0 if 'HALT' in first_line else 1
        df = pd.read_csv(file_path, header=header)

        # some files have unnamed columns
        df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
        df.columns = ['HALT', 'Time']
        
        #
        # some of the time values are not valid, so we need to filter them out
        df = df[df['Time'].str.contains(r'^\d{1,2}:\d{2}\s[AP]M$', na=False)]
        
        times = [datetime.strptime(time_str, '%I:%M %p') for time_str in df['Time']]
        stops = df['HALT'].tolist()
        
        time_matrix = []
        for i in range(len(times)):
            row = []
            for j in range(len(times)):
                time_diff = (times[j] - times[i]).total_seconds() / 60
                row.append(abs(time_diff))
            time_matrix.append(row)
            
        return {"stops": stops, "time_matrix": time_matrix}
    except Exception as e:
        print(f"Error processing file {file_path}: {e}")
        return None

def main():
    """
    Main function to process all route files and generate the time matrix.
    """
    route_files = glob.glob('data/routes/Route*.csv')
    all_routes_data = {}

    for file in route_files:
        route_name = file.split('/')[-1].split('.')[0]
        route_data = calculate_time_matrix(file)
        if route_data:
            all_routes_data[route_name] = route_data

    with open('output/reports/route_time_matrix.json', 'w') as f:
        json.dump(all_routes_data, f, indent=4)

if __name__ == '__main__':
    main()
