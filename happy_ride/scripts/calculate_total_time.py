
import pandas as pd
import glob
from datetime import datetime

def calculate_total_time(file_path):
    """
    Calculates the total time for a single route from a CSV file.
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
        
        if len(df) < 2:
            return None

        start_time_str = df['Time'].iloc[0]
        end_time_str = df['Time'].iloc[-1]

        start_time = datetime.strptime(start_time_str, '%I:%M %p')
        end_time = datetime.strptime(end_time_str, '%I:%M %p')

        total_time = (end_time - start_time).total_seconds() / 60
        
        return total_time
    except Exception as e:
        print(f"Error processing file {file_path}: {e}")
        return None

def main():
    """
    Main function to process all route files and generate the total time report.
    """
    route_files = glob.glob('data/routes/Route*.csv')
    results = []

    for file in route_files:
        route_name = file.split('/')[-1].split('.')[0]
        total_time = calculate_total_time(file)
        if total_time is not None:
            results.append({'Route': route_name, 'Total Time (minutes)': total_time})

    df = pd.DataFrame(results)
    df.to_csv('output/reports/route_total_time.csv', index=False)

if __name__ == '__main__':
    main()
