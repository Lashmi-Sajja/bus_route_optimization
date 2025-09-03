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
