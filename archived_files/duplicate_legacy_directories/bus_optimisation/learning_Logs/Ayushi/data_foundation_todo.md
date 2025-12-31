# Bus Route Optimization - Data Foundation Tasks

### **Phase 1: Project Scaffolding**

1.  **Create Root Directories**
    -   [X] `mkdir models`
    -   [X] `mkdir data`

2.  **Establish Python Packages**
    -   [X] `touch models/__init__.py`
    -   [X] `touch data/__init__.py`

### **Phase 2: Core Data Modeling (`models/structures.py`)**

3.  **Create Model File**
    -   [X] `touch models/structures.py`

4.  **Define `Stop` Class**
    -   [X] Add `name: str` and `demand: int` attributes.
    -   [X] Add type hints and docstrings.

5.  **Define `Bus` Class**
    -   [X] Add `id: int` and `capacity: int` attributes.
    -   [X] Add type hints and docstrings.

6.  **Define `Route` Class**
    -   [X] Add `stops: list[Stop]` and `total_demand: int` attributes.
    -   [X] Add type hints and docstrings.

### **Phase 3: Data Input and Sample Data (`data/`)**

7.  **Create Sample `locations.txt`**
    -   [X] Create the file `data/locations.txt`.
    -   [X] Populate it with `Stop Name, Student Count` for at least 10 stops.

8.  **Create Input Handler File**
    -   [X] `touch data/input_handler.py`

9.  **Implement `load_stops_from_file` Function**
    -   [X] Define the function signature with file path argument and `list[Stop]` return type.
    -   [X] Implement file reading logic.
    -   [X] Implement parsing logic to split lines into name and count.
    -   [X] Implement object creation to instantiate `Stop` objects.
    -   [X] Add error handling for file not found or parsing errors.
    -   [X] Add type hints and docstrings.

### **Phase 4: Data Validation (`data/`)**

10. **Create Validator File**
    -   [X] `touch data/data_validator.py`

11. **Implement `validate_stops` Function**
    -   [X] Define the function signature with `list[Stop]` argument and return type.
    -   [X] Add a check for `demand > 0` on all stops.
    -   [X] Add a check to ensure there are no duplicate stop names.
    -   [X] Log warnings or raise errors for invalid data.
    -   [X] Return a validated list of `Stop` objects.
    -   [X] Add type hints and docstrings.

---

### **Project Goals:**

1.  **Clear Separation of Concerns:** Isolate data models, input, and validation.
2.  **Robust Data Handling:** Ensure data integrity and error checking.
3.  **Maintainable Code:** Produce clean, documented, and reusable code.
4.  **Enhanced Testability:** Structure code for easy unit testing.