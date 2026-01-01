# User Guide

## Getting Started

1. Set up your environment:
   ```bash
   uv venv
   source .venv/bin/activate
   uv sync
   ```

2. Prepare your data files in the `data/` directory

3. Run the optimization:
   ```bash
   python scripts/main.py
   ```

## Data Format

### students.csv
- student_id: Unique identifier
- student_name: Full name
- pickup_location: Address or location name

### fleet_config.yaml
- Define your bus fleet with IDs and capacities
