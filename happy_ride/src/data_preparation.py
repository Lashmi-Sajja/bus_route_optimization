import pandas as pd
import yaml
from pathlib import Path

class DataPreparation:
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)
        self.students_file = self.data_dir / "students.csv"
        self.fleet_config_file = self.data_dir / "fleet_config.yaml"
        
    def load_and_clean_students(self):
        """Load and clean student data from CSV"""
        # Read raw CSV
        with open(self.students_file, 'r') as f:
            lines = f.readlines()
        
        # Extract student data sections
        students_data = []
        current_section = None
        
        for line in lines:
            line = line.strip()
            if "STUDENTS LIST FOR ROUTE" in line:
                current_section = "students"
                continue
            elif "EMPLOYEES LIST FOR ROUTE" in line:
                current_section = "employees"
                continue
            elif line.startswith("Sl.No,Roll.No,Name,Halt"):
                continue
            elif current_section == "students" and line and not line.startswith("Sl.No."):
                parts = line.split(',')
                if len(parts) >= 4 and parts[1].strip():
                    students_data.append({
                        'student_id': parts[1].strip(),
                        'student_name': parts[2].strip(),
                        'pickup_location': parts[3].strip()
                    })
        
        return pd.DataFrame(students_data)
    
    def validate_data(self, df):
        """Validate student data integrity"""
        issues = []
        
        # Check for missing values
        if df['student_id'].isnull().any():
            issues.append("Missing student IDs found")
        if df['student_name'].isnull().any():
            issues.append("Missing student names found")
        if df['pickup_location'].isnull().any():
            issues.append("Missing pickup locations found")
            
        # Check for duplicates
        duplicates = df[df.duplicated(subset=['student_id'], keep=False)]
        if not duplicates.empty:
            issues.append(f"Duplicate student IDs: {duplicates['student_id'].tolist()}")
            
        return issues
    
    def get_unique_stops(self, df):
        """Extract unique pickup stops"""
        return sorted(df['pickup_location'].unique())
    
    def load_fleet_config(self):
        """Load fleet configuration"""
        with open(self.fleet_config_file, 'r') as f:
            return yaml.safe_load(f)
    
    def prepare_data(self):
        """Main data preparation process"""
        print("Starting data preparation...")
        
        # Load student data
        students_df = self.load_and_clean_students()
        print(f"Loaded {len(students_df)} students")
        
        # Validate data
        issues = self.validate_data(students_df)
        if issues:
            print("Data validation issues:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print("Data validation passed")
        
        # Get unique stops
        unique_stops = self.get_unique_stops(students_df)
        print(f"Found {len(unique_stops)} unique pickup stops")
        
        # Load fleet config
        fleet_config = self.load_fleet_config()
        print(f"Fleet configuration loaded: {len(fleet_config['buses'])} buses")
        
        # Save cleaned data
        output_file = self.data_dir / "cleaned_students.csv"
        students_df.to_csv(output_file, index=False)
        print(f"Cleaned data saved to {output_file}")
        
        return {
            'students': students_df,
            'unique_stops': unique_stops,
            'fleet_config': fleet_config,
            'validation_issues': issues
        }

if __name__ == "__main__":
    prep = DataPreparation()
    result = prep.prepare_data()
