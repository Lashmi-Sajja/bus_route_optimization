#!/usr/bin/env python3
"""Quick setup for new academic year"""
import sys
import shutil
from pathlib import Path

def setup_new_year(new_year):
    """Setup configuration and data files for new year"""
    print(f"🗓️  Setting up bus optimization for year {new_year}")
    
    # Update config.py
    config_file = Path("config.py")
    if config_file.exists():
        with open(config_file, 'r') as f:
            content = f.read()
        
        # Replace year in config
        old_year_line = 'CURRENT_YEAR = "'
        if old_year_line in content:
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if line.startswith(old_year_line):
                    lines[i] = f'CURRENT_YEAR = "{new_year}"'
                    break
            
            with open(config_file, 'w') as f:
                f.write('\n'.join(lines))
            
            print(f"   ✅ Updated config.py for year {new_year}")
        else:
            print(f"   ⚠️  Could not find year setting in config.py")
    
    # Create data directory structure
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    
    # Create placeholder for new student data
    new_student_file = data_dir / f"students_{new_year}.csv"
    if not new_student_file.exists():
        # Create template file
        with open(new_student_file, 'w') as f:
            f.write("student_id,halt,grade\n")
            f.write("# Add student data here or use standardize_data.py\n")
        print(f"   📝 Created template: {new_student_file}")
    
    # Copy previous year results as reference
    prev_year = str(int(new_year) - 1)
    prev_results = Path(f"annual_results_{prev_year}.json")
    if prev_results.exists():
        reference_file = Path(f"reference_results_{prev_year}.json")
        shutil.copy2(prev_results, reference_file)
        print(f"   📋 Saved previous year reference: {reference_file}")
    
    print(f"\n✅ Setup complete for {new_year}!")
    print(f"📝 Next steps:")
    print(f"   1. Add student data to: data/students_{new_year}.csv")
    print(f"   2. Or use: python standardize_data.py <input_file> data/students_{new_year}.csv")
    print(f"   3. Run: python run_annual_optimization.py")

def main():
    if len(sys.argv) != 2:
        print("Usage: python setup_new_year.py <year>")
        print("Example: python setup_new_year.py 2025")
        sys.exit(1)
    
    new_year = sys.argv[1]
    
    try:
        int(new_year)  # Validate year format
    except ValueError:
        print(f"❌ Invalid year format: {new_year}")
        sys.exit(1)
    
    setup_new_year(new_year)

if __name__ == "__main__":
    main()
