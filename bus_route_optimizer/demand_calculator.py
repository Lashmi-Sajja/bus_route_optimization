"""Calculate stop demands from student data"""
import pandas as pd
from collections import defaultdict
import config

def calculate_stop_demands(student_file):
    """Generate demand per stop from student data"""
    print(f"📊 Calculating stop demands from: {student_file}")
    
    try:
        df = pd.read_csv(student_file)
        
        # Group by halt and count students
        demand_counts = df['halt'].value_counts().to_dict()
        
        # Clean stop names (remove quotes, normalize)
        cleaned_demands = {}
        for stop, count in demand_counts.items():
            if pd.notna(stop):
                clean_stop = str(stop).strip().strip('"')
                if clean_stop:
                    cleaned_demands[clean_stop] = count
        
        total_students = sum(cleaned_demands.values())
        print(f"   ✅ Total students: {total_students}")
        print(f"   ✅ Unique stops: {len(cleaned_demands)}")
        
        # Show top demand stops
        sorted_demands = sorted(cleaned_demands.items(), key=lambda x: x[1], reverse=True)
        print(f"   📊 Top 5 demand stops:")
        for stop, count in sorted_demands[:5]:
            print(f"      {stop}: {count} students")
        
        return cleaned_demands
        
    except Exception as e:
        print(f"❌ Error calculating demands: {e}")
        return {}

def load_bus_capacities():
    """Load bus capacity configuration"""
    print(f"🚌 Loading bus capacities from: {config.BUS_CAPACITIES_FILE}")
    
    try:
        capacities = []
        with open(config.BUS_CAPACITIES_FILE, 'r') as f:
            for line in f:
                if 'Capacity:' in line:
                    capacity = int(line.split('Capacity:')[1].strip())
                    capacities.append(capacity)
        
        print(f"   ✅ Loaded {len(capacities)} bus capacities")
        print(f"   📊 Capacity range: {min(capacities)}-{max(capacities)} students")
        
        return capacities
        
    except Exception as e:
        print(f"❌ Error loading capacities: {e}")
        return [50] * 15  # Default fallback

if __name__ == "__main__":
    demands = calculate_stop_demands(config.STUDENT_DATA_FILE)
    capacities = load_bus_capacities()
