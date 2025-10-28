"""Data validation for annual optimization"""
import pandas as pd
from pathlib import Path
import config

def validate_student_data(file_path):
    """Validate student data format and content"""
    print(f"📋 Validating student data: {file_path}")
    
    if not Path(file_path).exists():
        print(f"❌ File not found: {file_path}")
        return False
    
    try:
        df = pd.read_csv(file_path)
        print(f"   ✅ File loaded: {len(df)} records")
        
        # Check required columns
        required_cols = ['halt']  # Adjust based on your CSV structure
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            print(f"   ❌ Missing columns: {missing_cols}")
            return False
        
        # Check for empty halt names
        empty_halts = df['halt'].isna().sum()
        if empty_halts > 0:
            print(f"   ⚠️  Empty halt names: {empty_halts} records")
        
        # Show halt distribution
        halt_counts = df['halt'].value_counts()
        print(f"   📊 Unique stops: {len(halt_counts)}")
        print(f"   📊 Top 5 stops: {halt_counts.head().to_dict()}")
        
        return True
        
    except Exception as e:
        print(f"❌ Validation error: {e}")
        return False

def validate_locations_file():
    """Validate locations master file"""
    print(f"📍 Validating locations file: {config.LOCATIONS_FILE}")
    
    if not Path(config.LOCATIONS_FILE).exists():
        print(f"❌ Locations file not found")
        return False
    
    try:
        df = pd.read_csv(config.LOCATIONS_FILE)
        print(f"   ✅ Locations loaded: {len(df)} stops")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    validate_student_data(config.STUDENT_DATA_FILE)
    validate_locations_file()
