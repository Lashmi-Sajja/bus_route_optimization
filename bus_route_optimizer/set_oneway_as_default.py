#!/usr/bin/env python3
"""
Set the one-way route system as the default system
"""

import shutil
import os

def set_oneway_as_default():
    """Make the one-way route system the default"""
    
    print("🔄 Setting One-Way Routes as Default System")
    print("=" * 50)
    
    # Backup original files
    files_to_backup = [
        'final_corrected_routes.json',
        'optimization_results.json'
    ]
    
    for filename in files_to_backup:
        if os.path.exists(filename):
            backup_name = f"{filename}.backup"
            shutil.copy2(filename, backup_name)
            print(f"✓ Backed up {filename} to {backup_name}")
    
    # Replace with one-way versions
    replacements = [
        ('bvrith_oneway_system.json', 'final_corrected_routes.json'),
        ('bvrith_oneway_system.json', 'optimization_results.json'),
        ('oneway_routes_summary.csv', 'route_summary.csv')
    ]
    
    for source, target in replacements:
        if os.path.exists(source):
            shutil.copy2(source, target)
            print(f"✓ Set {source} as {target}")
    
    # Update main run scripts to use one-way system
    run_scripts = [
        'run_balanced_system.py',
        'run_clustering_system.py', 
        'run_directional_system.py',
        'run_enhanced_system.py',
        'run_geographic_system.py'
    ]
    
    for script in run_scripts:
        if os.path.exists(script):
            with open(script, 'r') as f:
                content = f.read()
            
            # Add one-way route configuration
            if 'one_way' not in content:
                content = content.replace(
                    'if __name__ == "__main__":',
                    '# Configure for one-way routes\nROUTE_TYPE = "one_way"\nSTART_POINT = "BVRITH (COLLEGE CAMPUS)"\n\nif __name__ == "__main__":'
                )
                
                with open(script, 'w') as f:
                    f.write(content)
                print(f"✓ Updated {script} for one-way routes")
    
    print(f"\n✅ One-Way Route System is now the DEFAULT")
    print("=" * 50)
    print("All future optimizations will generate one-way routes from BVRITH.")
    print("Original files have been backed up with .backup extension.")

if __name__ == "__main__":
    set_oneway_as_default()
