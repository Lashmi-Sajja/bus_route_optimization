# 🚌 Bus Route Optimisation – GA Approach

---

## 📚 What I Learnt

- ✅ **What GA (Genetic Algorithm) is**
### What is a Genetic Algorithm?
A Genetic Algorithm (GA) is a type of artificial intelligence that mimics the process of natural selection to solve optimization problems. It works by creating a population of potential solutions, or chromosomes, and then iteratively "evolving" them over generations. In each generation, the algorithm evaluates the fitness of each solution, selects the fittest ones to be parents, and then combines their traits through crossover and mutation to create a new generation of children. This process leads to increasingly better solutions over time.

- ✅ **How GA helps with the project**
For this project, the GA helps by efficiently exploring a vast number of possible bus route combinations to find the most optimal one.
---

## 🔄 Code Workflow

### 🖼️ Flowchart
![Bus Optimisation Flowchart](images/flowchart.png)

---

## 🧩 Code Analysis

Here’s a breakdown of the key functions used in the code and their roles:

---

### 🔧 Functions Overview

- `create_random_data`
- `__init__` (within `Chromosome` class)
- `create_initial_population`
- `calculate_fitness`
- `select_parents`
- `crossover`
- `mutate`

---

### 📜 Function Details

#### 1️⃣ `create_random_data`
- **Purpose:** Generate synthetic dataset for the bus route problem.  
- **Functionality:**  
  - Defines bus stops with coordinates & number of students.  
  - Prepares distance matrix between stops.  
- **Output:**  
  - Dictionary → Stop names → Coordinates + Student counts  
  - Pandas DataFrame → Distance matrix  
  - Dictionary → Stop names → (x, y) coordinates  
  - Dictionary → Stop names → Student counts  

---

#### 2️⃣ `__init__` (Chromosome Class)
- **Purpose:** Initialise a `Chromosome` object representing one solution.  
- **Functionality:**  
  - Stores routes, sets `fitness`, `travel_time`, `utilization` to defaults.  
- **Output:** A fully initialised `Chromosome` instance.

---

#### 3️⃣ `create_initial_population`
- **Purpose:** Generate initial random solutions (chromosomes).  
- **Functionality:**  
  - Randomly distributes stops across buses.  
  - Respects bus capacity constraints.  
  - Adds **Depot** at start & end of each route.  
- **Output:** List of `Chromosome` objects (random population).

---

#### 4️⃣ `calculate_fitness`
- **Purpose:** Evaluate quality of each solution.  
- **Functionality:**  
  - Calculates total route distance.  
  - Adds penalties for over-capacity buses or unassigned stops.  
  - Computes **fitness** = `1 / (total_cost)`.  
- **Output:** Updated `Chromosome` with `fitness`, `travel_time`, `utilization`.

---

#### 5️⃣ `select_parents`
- **Purpose:** Pick parents for crossover (next generation).  
- **Functionality:**  
  - Uses **Tournament Selection** → selects best among random sample.  
- **Output:** One `Chromosome` selected as a parent.

---

#### 6️⃣ `crossover`
- **Purpose:** Combine parents’ routes to create a child solution.  
- **Functionality:**  
  - Merges part of Parent A routes with Parent B routes.  
  - Repairs duplicates/missing stops.  
- **Output:** New `Chromosome` (child).

---

#### 7️⃣ `mutate`
- **Purpose:** Introduce random variation (avoid local optima).  
- **Functionality:**  
  - With probability `mutation_rate`, swaps two stops.  
- **Output:** Mutated `Chromosome` (slightly changed solution).

---

## 🖥️ Output Screens

Here’s a glimpse of the program in action:

![Debugging Screen](images/image1.png)

![Brief](images/image2.png)

![Workflow](images/image3.png)

![Workflow](images/image4.png)
