import csv

def parse_student_data(input_file, output_file):
    with open(input_file, 'r') as infile, open(output_file, 'w', newline='') as outfile:
        writer = csv.writer(outfile)
        writer.writerow(['sl_no', 'roll_no', 'name', 'route', 'halt'])

        for line in infile:
            line = line.strip()
            if not line or "Second year" in line or "Sl.No" in line or "Sub Total" in line:
                continue

            parts = line.split('	')
            if len(parts) >= 5:
                sl_no = parts[0].strip()
                roll_no = parts[1].strip()
                name = parts[2].strip()
                route = parts[3].strip()
                halt = parts[4].strip()
                writer.writerow([sl_no, roll_no, name, route, halt])

parse_student_data('/home/aps/bus_optimisation/data_foundation/real_dataset.txt', '/home/aps/bus_optimisation/data_foundation/student_data.csv')