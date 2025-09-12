
import csv

def create_locations_file(input_file, output_file):
    with open(input_file, 'r') as infile, open(output_file, 'w', newline='') as outfile:
        reader = csv.DictReader(infile)
        writer = csv.writer(outfile)
        writer.writerow(['id', 'name', 'address'])

        unique_stops = set()
        for row in reader:
            unique_stops.add(row['halt'].strip())

        # Add college campus if not present
        unique_stops.add("College Campus")

        for i, stop in enumerate(sorted(list(unique_stops))):
            address = f'{stop}, Hyderabad, India'
            writer.writerow([i + 1, stop, address])

create_locations_file('/home/aps/bus_optimisation/data_foundation/student_data.csv', '/home/aps/bus_optimisation/data_foundation/locations.csv')
