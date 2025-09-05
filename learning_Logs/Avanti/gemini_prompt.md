# Gemini CLI Instructions - Avanti (Integration & Testing Lead)

You are working inside the repository:
`~/Desktop/routers_avanti/bus_optimisation`

Your focus is **Day 1 tasks only** (setup, logging, dataset, and testing framework).  
Do not implement any algorithm code — that belongs to other team members.

---

## 1. Setup with uv
- Initialize a `uv` environment in this repo (not pip).
- Ensure `pyproject.toml` is created.
- Add dependencies with `uv add`:
  - `pytest` (for testing)
  - `black` (for code formatting)

---

## 2. Folder Structure
Under the path `learning_logs/Avanti/`, create these folders and files:

learning_logs/Avanti/
├── utils/
│ └── time_calculator.py
├── tests/
│ ├── test_integration.py
│ ├── test_metrics.py
├── datasets/
│ └── mock_dataset.csv
└── logs/
└── avanti_log.md

yaml
Copy code

---

## 3. Mock Dataset
Inside `learning_logs/Avanti/datasets/mock_dataset.csv` create:

stop_id,demand
S1,5
S2,3
S3,2

bash
Copy code

---

## 4. Time Matrix (placeholder for testing only)
Inside `learning_logs/Avanti/utils/time_calculator.py` add a minimal hardcoded travel time matrix:

```python
time_matrix = {
    ("Depot", "S1"): 4,
    ("Depot", "S2"): 6,
    ("Depot", "S3"): 8,
    ("S1", "S2"): 3,
    ("S2", "S3"): 5,
    ("S1", "S3"): 7,
    # assume symmetry
}
5. Learning Log
Inside learning_logs/Avanti/logs/avanti_log.md add:

markdown
Copy code
# Avanti's Learning Log

## Day 1 - Setup & Foundation

### What I Did
- 

### What I Learned
- 

### Challenges Faced
- 

### Next Steps
- 
6. Empty Test Files
Create these with simple placeholders so pytest passes:

learning_logs/Avanti/tests/test_integration.py

python
Copy code
def test_placeholder_integration():
    assert True
learning_logs/Avanti/tests/test_metrics.py

python
Copy code
def test_placeholder_metrics():
    assert True
7. Git Commits
Use conventional commits. Commit changes in steps:

chore: setup uv environment and dependencies

chore: create Avanti project structure under learning_logs

data: add mock dataset

docs: add Day 1 learning log template

test: add placeholder test files

8. Verification
Run pytest to confirm the testing framework works.

Run black --check . to ensure code style passes.

Confirm this repo tree exists:

bash
Copy code
learning_logs/Avanti/
  ├── utils/time_calculator.py
  ├── tests/test_integration.py
  ├── tests/test_metrics.py
  ├── datasets/mock_dataset.csv
  └── logs/avanti_log.md
Gemini CLI Instructions - Avanti (Integration & Testing Lead)  
You are working inside the repository:  
~/Desktop/routers_avanti/bus_optimisation  

Your focus is Day 2 tasks only (integration testing and system validation).  
Continue from the files you created in Day 1.  
Do not create new duplicates — extend or update existing files.  


1. main.py (extend)
- Currently a placeholder (Day 1). Extend it to implement the integration pipeline.  
- Add function `run_pipeline(file_path)`:
  - Load dataset from Excel/CSV.  
  - Call `utils/time_calculator.py` for time matrix.  
  - Call Clarke & Wright + Local Search (placeholder calls, just simulate outputs).  
  - Call validators from `utils/validators.py`.  
  - Print summary to console.  
  - Append results to `reports/validation_log.txt`.  

- Keep the pytest placeholder code working.  
- Add `if __name__ == "__main__":` block to run:  
  ```bash
  python main.py data/Route_6.xlsx
utils/validators.py

Add this new file under Avanti/utils/.

Implement validate_routes(routes, buses, time_matrix) with system-level checks:

All stops covered once

Capacity not exceeded

Depot start/end

Distance consistency

Return True if all checks pass, else raise AssertionError.

tests/test_integration.py (extend)

Keep existing Day 1 placeholder test.

Add new pytest tests:

test_pipeline_runs() → ensure run_pipeline("data/Route_6.xlsx") executes.

test_validators_pass() → ensure validate_routes() returns True for pipeline output.

Reports

Create reports/validation_log.txt (new folder if missing).

For each dataset (Route_6, Route_8, Route_10, Route_13), append logs like:

sql
Copy code
Dataset: Route_6.xlsx
Initial routes: <N>
After Clarke-Wright merging: <M>
After Local Search: <K> (distance improved X → Y)

Validation checks:
✔ All stops covered
✔ Capacity OK
✔ Depot start/end OK
✔ Distance consistency OK
logs/avanti_log.md (extend)

Append new section for Day 2:

markdown
Copy code
## Day 2 - Integration & Validation

### What I Did
- Extended main.py to implement integration pipeline
- Added validators for route checks (coverage, capacity, depot, distance)
- Ran integration tests on Routes 6, 8, 10, 13

### Outputs
- Pipeline runs completed successfully
- Validation checks passed
- Example from Route_6:
Initial routes: 12
After Clarke-Wright merging: 7
After Local Search: 6 (distance improved 340 → 280)

sql
Copy code

### Next Steps
- Collect performance metrics
- Prepare final integration for Day 3
Git Commits
Use conventional commits in sequence:

feat: extend main.py with integration pipeline

feat: add validators for system-level checks

test: extend integration tests for pipeline validation

data: add validation log for routes 6, 8, 10, 13

docs: update Day 2 entry in learning log

Verification

Run pytest -v → all tests pass.

Run pipeline for all four datasets (Route_6, Route_8, Route_10, Route_13).

Confirm results logged in reports/validation_log.txt.