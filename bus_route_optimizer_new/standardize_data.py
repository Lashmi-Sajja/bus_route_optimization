#!/usr/bin/env python3
"""Standardize student data from various input formats"""
import pandas as pd
import sys
from pathlib import Path

def standardize_student_data(input_file, output_file):
    """Convert various input formats to standard format"""
    print(f"📝 Standardizing data: {input_file} → {output_file}")
    
    try:
        # Detect file type and load
        if input_file.endswith('.xlsx') or input_file.endswith('.xls'):
            df = pd.read_excel(input_file)
        elif input_file.endswith('.csv'):
            df = pd.read_csv(input_file)
        else:
            print(f"❌ Unsupported file format: {input_file}")
            return False
        
        print(f"   📊 Input records: {len(df)}")
        print(f"   📊 Input columns: {list(df.columns)}")
        
        # Map common column names to standard format
        column_mapping = {
            'halt_name': 'halt',
            'stop_name': 'halt', 
            'bus_stop': 'halt',
            'location': 'halt',
            'student_halt': 'halt',
            'pickup_point': 'halt'
        }
        
        # Rename columns
        df = df.rename(columns=column_mapping)
        
        # Ensure required columns exist
        if 'halt' not in df.columns:
            print("❌ No halt/stop column found!")
            print(f"Available columns: {list(df.columns)}")
            return False
        
        # Clean and standardize halt names
        df['halt'] = df['halt'].astype(str).str.strip().str.strip('"')
        df = df[df['halt'].notna() & (df['halt'] != 'nan') & (df['halt'] != '')]
        
        # Add student_id if missing
        if 'student_id' not in df.columns:
            df['student_id'] = range(1, len(df) + 1)
        
        # Select standard columns
        standard_columns = ['student_id', 'halt']
        if 'grade' in df.columns:
            standard_columns.append('grade')
        
        df_standard = df[standard_columns].copy()
        
        # Save standardized data
        df_standard.to_csv(output_file, index=False)
        
        print(f"   ✅ Standardized records: {len(df_standard)}")
        print(f"   ✅ Unique stops: {df_standard['halt'].nunique()}")
        print(f"   💾 Saved to: {output_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ Standardization error: {e}")
        return False

def main():
    if len(sys.argv) != 3:
        print("Usage: python standardize_data.py <input_file> <output_file>")
        print("Example: python standardize_data.py raw_students_2025.xlsx data/students_2025.csv")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    if not Path(input_file).exists():
        print(f"❌ Input file not found: {input_file}")
        sys.exit(1)
    
    # Create output directory if needed
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    
    success = standardize_student_data(input_file, output_file)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
