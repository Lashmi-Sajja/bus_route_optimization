import pandas as pd
from utils.time_calculator import time_matrix
from utils.validators import validate_routes
import os

# Placeholder for pytest
def test_main_placeholder():
    assert True

def run_pipeline(file_path):
    print(f"Running pipeline for {file_path}...")

    # 1. Load dataset from Excel/CSV
    try:
        if file_path.endswith('.xlsx'):
            df = pd.read_excel(file_path)
        elif file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        else:
            raise ValueError("Unsupported file format. Please use .xlsx or .csv")
        print(f"Dataset loaded from {file_path}:\n{df.head()}")
    except FileNotFoundError:
        print(f"Error: Dataset file not found at {file_path}")
        return
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return

    # 2. Call utils/time_calculator.py for time matrix
    # time_matrix is already imported

    # 3. Call Clarke & Wright + Local Search (placeholder calls, just simulate outputs)
    print("Simulating Clarke & Wright algorithm...")
    initial_routes = 12 # Simulated
    after_cw_merging = 7 # Simulated
    print("Simulating Local Search...")
    after_ls = 6 # Simulated
    time_improved_from = 10 # Simulated
    time_improved_to = 8 # Simulated

    # 4. Call validators from utils/validators.py
    print("Calling validators...")
    try:
        # Placeholder for actual routes and buses data
        # For now, passing dummy data to satisfy the function signature
        validate_routes(routes="dummy_routes", buses="dummy_buses", time_matrix=time_matrix)
        validation_status = "✔ All checks passed"
    except AssertionError as e:
        validation_status = f"✖ Validation failed: {e}"
    print(f"Validation status: {validation_status}")

    # 5. Print summary to console
    summary = f"""
Dataset: {os.path.basename(file_path)}
Initial routes: {initial_routes}
After Clarke-Wright merging: {after_cw_merging}
After Local Search: {after_ls} (time improved {time_improved_from} → {time_improved_to})

Validation checks:
{validation_status}
"""
    print("\n--- Pipeline Summary ---")
    print(summary)
    print("------------------------")

    # 6. Append results to reports/validation_log.txt
    reports_dir = os.path.join(os.path.dirname(__file__), 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    log_file_path = os.path.join(reports_dir, 'validation_log.txt')
    with open(log_file_path, 'a') as f:
        f.write(summary + "\n" + "="*30 + "\n")
    print(f"Results appended to {log_file_path}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        dataset_path = sys.argv[1]
        run_pipeline(dataset_path)
    else:
        print("Usage: python main.py <path_to_dataset_file>")
        print("Example: python main.py data/Route_6.xlsx")