# Avanti's Learning Log

## Day 1 - Setup & Foundation

### What I Did
- Set up the project environment with `uv` and added `pytest` and `black` as dependencies.
- Created the project structure, including directories for `utils`, `tests`, `datasets`, and `logs`.
- Added a mock dataset, placeholder tests, and a `.gitignore` file.

### Key Learnings
- Best practices for project setup using `uv` for dependency management.
- The importance of `.gitignore` for maintaining a clean and efficient repository.

### Challenges
- Encountered and resolved tool limitations related to file system access outside the immediate workspace.
- Ensured a passing test suite from the beginning by implementing placeholder tests.

## Day 2 - Debugging and Consolidation

### Key Learnings
- When `uv run` fails to find an executable (like `pytest` or `black`), you can use `uv run python -m <module>` as a robust alternative. This is often necessary due to how different OSes and Python distributions handle executables in virtual environments (e.g., PEP 668).
- Avoid creating nested `pyproject.toml` files. A single, root-level `pyproject.toml` should manage the entire project's dependencies to prevent conflicts and confusion.
- The `externally-managed-environment` error on Debian-based systems indicates a conflict between system packages and `pip` or other package managers. Using a dedicated virtual environment is crucial.

### Challenges
- Diagnosed a complex issue where `uv` did not create executable shims in `.venv/bin`, leading to `uv run` failures.
- Cleaned up a messy state caused by an accidental nested `pyproject.toml`, which led to conflicting project definitions.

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
After Local Search: 6 (time improved 10 → 8)

### Next Steps
- Collect performance metrics
- Prepare final integration for Day 3