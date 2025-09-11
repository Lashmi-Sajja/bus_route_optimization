import streamlit as st
import numpy as np
import random
import pandas as pd
import time

# --- Configuration ---
DARK_PURPLE = "#2D1B69"
MEDIUM_PURPLE = "#553C9A" 
LIGHT_PURPLE = "#7C3AED"
ACCENT_BLUE = "#3B82F6"
DARK_BG = "#1A1A2E"
CARD_BG = "#16213E"
SUCCESS_COLOR = "#10B981"
WARNING_COLOR = "#F59E0B"
ERROR_COLOR = "#EF4444"

# --- Sudoku Problem Definition ---
initial_grid = np.array([
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9]
])

# --- Styling Functions ---
def apply_dark_theme():
    """Apply dark purple/blue theme with white text"""
    st.markdown("""
    <style>
        /* Main app background */
        .stApp {
            background: linear-gradient(135deg, #0F0F23 0%, #1A1A2E 50%, #16213E 100%);
            color: white;
        }
        
        /* Headers */
        h1, h2, h3, h4, h5, h6 {
            color: white !important;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
        }
        
        h1 {
            background: linear-gradient(45deg, #7C3AED, #3B82F6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-align: center;
            font-size: 3rem;
            margin-bottom: 0.5rem;
        }
        
        /* Sidebar */
        .stSidebar {
            background: linear-gradient(180deg, #2D1B69 0%, #1A1A2E 100%);
        }
        
        .stSidebar .stMarkdown, .stSidebar label {
            color: white !important;
        }
        
        /* Buttons */
        .stButton > button {
            background: linear-gradient(45deg, #7C3AED, #3B82F6);
            color: white;
            border: none;
            border-radius: 12px;
            font-weight: bold;
            padding: 0.75rem 1.5rem;
            font-size: 1.1rem;
            box-shadow: 0 4px 15px rgba(124, 58, 237, 0.4);
            transition: all 0.3s ease;
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 25px rgba(124, 58, 237, 0.6);
            background: linear-gradient(45deg, #8B5CF6, #60A5FA);
        }
        
        /* DataFrame styling */
        .stDataFrame {
            background: rgba(22, 33, 62, 0.8);
            border-radius: 15px;
            padding: 20px;
            box-shadow: 0 8px 25px rgba(0,0,0,0.3);
            border: 2px solid rgba(124, 58, 237, 0.3);
        }
        
        /* Cards and containers */
        .info-card {
            background: linear-gradient(135deg, rgba(22, 33, 62, 0.9) 0%, rgba(45, 27, 105, 0.7) 100%);
            padding: 25px;
            border-radius: 15px;
            margin: 20px 0;
            border: 1px solid rgba(124, 58, 237, 0.3);
            box-shadow: 0 8px 25px rgba(0,0,0,0.2);
            color: white;
        }
        
        .success-card {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.2) 0%, rgba(5, 150, 105, 0.3) 100%);
            border: 1px solid rgba(16, 185, 129, 0.5);
            color: white;
            padding: 20px;
            border-radius: 12px;
            margin: 15px 0;
        }
        
        .warning-card {
            background: linear-gradient(135deg, rgba(245, 158, 11, 0.2) 0%, rgba(217, 119, 6, 0.3) 100%);
            border: 1px solid rgba(245, 158, 11, 0.5);
            color: white;
            padding: 20px;
            border-radius: 12px;
            margin: 15px 0;
        }
        
        /* Progress bar */
        .stProgress > div > div > div {
            background: linear-gradient(90deg, #7C3AED, #3B82F6);
        }
        
        /* Metrics */
        .stMetric {
            background: rgba(22, 33, 62, 0.6);
            padding: 15px;
            border-radius: 10px;
            border: 1px solid rgba(124, 58, 237, 0.3);
        }
        
        .stMetric label, .stMetric div {
            color: white !important;
        }
        
        /* Sliders */
        .stSlider label {
            color: white !important;
        }
        
        /* Checkbox */
        .stCheckbox label {
            color: white !important;
        }
        
        /* General text */
        p, div, span, .stMarkdown {
            color: white;
        }
        
        /* Caption text */
        .stCaption {
            color: rgba(255, 255, 255, 0.7) !important;
        }
    </style>
    """, unsafe_allow_html=True)

def display_grid(grid, title, key):
    """Display Sudoku grid with dark theme and white text"""
    if title.strip():
        st.subheader(title)
    
    df = pd.DataFrame(grid)
    
    def highlight_cells(val):
        styles_df = pd.DataFrame('', index=val.index, columns=val.columns)
        
        for row in range(9):
            for col in range(9):
                cell_val = val.iloc[row, col]
                is_fixed = initial_grid[row, col] != 0
                is_conflict = False
                
                # Check for conflicts
                if cell_val != 0:
                    # Row conflicts
                    row_counts = val.iloc[row, :].value_counts()
                    if cell_val in row_counts and row_counts[cell_val] > 1:
                        is_conflict = True
                        
                    # Column conflicts
                    col_counts = val.iloc[:, col].value_counts()
                    if cell_val in col_counts and col_counts[cell_val] > 1:
                        is_conflict = True
                        
                    # 3x3 subgrid conflicts
                    start_row, start_col = 3 * (row // 3), 3 * (col // 3)
                    subgrid = val.iloc[start_row:start_row+3, start_col:start_col+3]
                    subgrid_counts = pd.Series(subgrid.values.flatten()).value_counts()
                    if cell_val in subgrid_counts and subgrid_counts[cell_val] > 1:
                        is_conflict = True
                
                # Apply dark theme styles
                if is_fixed:
                    # Fixed cells - dark purple with white text
                    styles_df.iloc[row, col] = f'background-color: {DARK_PURPLE}; color: white; font-weight: bold; text-align: center; border: 1px solid {LIGHT_PURPLE};'
                elif is_conflict:
                    # Conflict cells - dark red with white text
                    styles_df.iloc[row, col] = f'background-color: {ERROR_COLOR}; color: white; font-weight: bold; text-align: center; border: 1px solid #DC2626;'
                elif cell_val == 0:
                    # Empty cells - dark background with gray text
                    styles_df.iloc[row, col] = f'background-color: {CARD_BG}; color: #9CA3AF; text-align: center; border: 1px solid #374151;'
                else:
                    # Filled cells - medium purple with white text
                    styles_df.iloc[row, col] = f'background-color: {MEDIUM_PURPLE}; color: white; font-weight: bold; text-align: center; border: 1px solid {LIGHT_PURPLE};'
        
        return styles_df

    st.dataframe(
        df.style.apply(highlight_cells, axis=None),
        key=key,
        hide_index=True,
        column_config={i: st.column_config.NumberColumn("", width=50) for i in range(9)},
        use_container_width=False,
        width=450,
        height=350
    )

# --- Genetic Algorithm Functions ---
def generate_initial_population(size):
    """Create initial population of random valid row-filled Sudoku grids"""
    population = []
    for _ in range(size):
        chromosome = initial_grid.copy()
        for i in range(9):
            row = chromosome[i]
            empty_positions = np.where(row == 0)[0]
            used_numbers = set(row[row != 0])
            available_numbers = list(set(range(1, 10)) - used_numbers)
            
            if len(empty_positions) > len(available_numbers):
                needed = len(empty_positions) - len(available_numbers)
                available_numbers.extend(random.choices(list(range(1, 10)), k=needed))
            
            np.random.shuffle(available_numbers)
            chromosome[i, empty_positions] = available_numbers[:len(empty_positions)]
        population.append(chromosome)
    return population

def calculate_fitness(chromosome):
    """Calculate fitness (lower = better, 0 = perfect solution)"""
    conflicts = 0
    
    # Column conflicts
    for col in chromosome.T:
        conflicts += len(col) - len(np.unique(col))
        
    # 3x3 subgrid conflicts
    for i in range(3):
        for j in range(3):
            box = chromosome[i*3:(i+1)*3, j*3:(j+1)*3].flatten()
            conflicts += len(box) - len(np.unique(box))
            
    return conflicts

def selection(population):
    """Tournament selection for parent chromosomes"""
    tournament_size = 3
    parents = []
    for _ in range(2):
        contenders = random.sample(population, tournament_size)
        best = min(contenders, key=calculate_fitness)
        parents.append(best.copy())
    return parents[0], parents[1]

def crossover(parent1, parent2):
    """Row-based crossover to create offspring"""
    child = initial_grid.copy()
    for i in range(9):
        if random.random() < 0.5:
            child[i] = parent1[i].copy()
        else:
            child[i] = parent2[i].copy()
    return child

def mutation(chromosome):
    """Mutate by swapping non-fixed numbers within rows"""
    chromosome = chromosome.copy()
    if random.random() < 0.4:  # 40% mutation rate
        row_idx = random.randint(0, 8)
        non_fixed = np.where(initial_grid[row_idx] == 0)[0]
        if len(non_fixed) >= 2:
            idx1, idx2 = random.sample(list(non_fixed), 2)
            chromosome[row_idx, idx1], chromosome[row_idx, idx2] = \
                chromosome[row_idx, idx2], chromosome[row_idx, idx1]
    return chromosome

# --- Main Application ---
def main():
    st.set_page_config(
        page_title="Dark Sudoku Solver with GA",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Apply dark theme
    apply_dark_theme()
    
    # Header
    st.title("🌌 Dark Sudoku Solver")
    st.markdown("### *Genetic Algorithm meets Dark Theme*")
    
    # Introduction card
    st.markdown("""
    <div class="info-card">
        <h3>🧬 About This Solver</h3>
        <p>This genetic algorithm evolves a population of potential solutions over multiple generations. 
        Each generation, the best solutions are selected, combined, and mutated to create even better offspring.</p>
        <p><strong>Goal:</strong> Reach fitness score of 0 (no conflicts)</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Display initial puzzle
    st.subheader("🎯 Initial Puzzle")
    display_grid(initial_grid, "", "initial")
    
    # Sidebar controls
    with st.sidebar:
        st.header("🛠️ Algorithm Parameters")
        
        population_size = st.slider(
            "Population Size", 
            min_value=20, max_value=200, value=80, step=10,
            help="Number of candidate solutions per generation"
        )
        
        max_generations = st.slider(
            "Max Generations", 
            min_value=50, max_value=1000, value=300, step=50,
            help="Maximum number of evolution cycles"
        )
        
        show_live_updates = st.checkbox(
            "Live Updates", value=True,
            help="Show intermediate results during solving"
        )
        
        st.markdown("---")
        run_solver = st.button("🚀 **START EVOLUTION**", use_container_width=True)
    
    # Main solver logic
    if run_solver:
        solve_sudoku(population_size, max_generations, show_live_updates)

def solve_sudoku(pop_size, max_gens, show_updates):
    """Main genetic algorithm solver with dark theme UI"""
    
    # Initialize
    population = generate_initial_population(pop_size)
    best_chromosome = min(population, key=calculate_fitness)
    fitness_history = []
    
    # UI containers
    progress_container = st.container()
    results_container = st.container()
    
    with progress_container:
        progress_bar = st.progress(0)
        status_col1, status_col2 = st.columns(2)
        
        with status_col1:
            generation_metric = st.empty()
        with status_col2:
            fitness_metric = st.empty()
    
    if show_updates:
        col1, col2 = st.columns([2, 1])
        with col1:
            live_grid = st.empty()
        with col2:
            live_chart = st.empty()
    
    # Evolution loop
    for generation in range(max_gens):
        best_fitness = calculate_fitness(best_chromosome)
        fitness_history.append(best_fitness)
        
        # Check for solution
        if best_fitness == 0:
            break
            
        # Update progress
        progress = (generation + 1) / max_gens
        progress_bar.progress(progress)
        
        generation_metric.metric("Generation", f"{generation + 1:,}")
        fitness_metric.metric("Best Fitness", best_fitness)
        
        # Live updates
        if show_updates and generation % 20 == 0:
            with live_grid:
                st.subheader(f"🧬 Evolution Progress - Gen {generation + 1}")
                display_grid(best_chromosome, "", f"live_{generation}")
                
            with live_chart:
                st.subheader("📊 Fitness Trend")
                if len(fitness_history) > 1:
                    chart_data = pd.DataFrame({
                        'Generation': range(len(fitness_history)),
                        'Fitness': fitness_history
                    })
                    st.line_chart(chart_data.set_index('Generation'), use_container_width=True)
        
        # Genetic operations
        new_population = []
        
        # Elitism - keep top 10%
        population.sort(key=calculate_fitness)
        elite_count = max(1, pop_size // 10)
        new_population.extend(population[:elite_count])
        
        # Generate offspring
        while len(new_population) < pop_size:
            parent1, parent2 = selection(population)
            child1 = mutation(crossover(parent1, parent2))
            child2 = mutation(crossover(parent2, parent1))
            new_population.extend([child1, child2])
        
        population = new_population[:pop_size]
        best_chromosome = min(population, key=calculate_fitness)
        
        time.sleep(0.005)  # Small delay for smooth animation
    
    # Final results
    display_final_results(best_chromosome, fitness_history, generation + 1)

def display_final_results(solution, history, generations_run):
    """Display final results with dark theme styling"""
    final_fitness = calculate_fitness(solution)
    
    st.markdown("---")
    st.header("🎊 Evolution Complete!")
    
    if final_fitness == 0:
        st.markdown("""
        <div class="success-card">
            <h2>🏆 PERFECT SOLUTION FOUND!</h2>
            <p>The genetic algorithm successfully evolved a complete Sudoku solution!</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="warning-card">
            <h3>⚡ Partial Success</h3>
            <p>Great progress made! <strong>{len(history[0:]) - final_fitness}</strong> conflicts resolved.</p>
            <p><strong>Remaining conflicts:</strong> {final_fitness}</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Results layout
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.subheader("🎯 Final Solution")
        display_grid(solution, "", "final_solution")
    
    with col2:
        st.subheader("📈 Evolution Statistics")
        
        # Metrics
        col2_1, col2_2 = st.columns(2)
        with col2_1:
            st.metric("Generations", f"{generations_run:,}")
            st.metric("Starting Fitness", history[0])
        with col2_2:
            st.metric("Final Fitness", final_fitness)
            improvement = history[0] - final_fitness
            st.metric("Conflicts Resolved", improvement, delta=improvement)
        
        # Performance chart
        if len(history) > 1:
            st.subheader("🔬 Fitness Evolution")
            chart_df = pd.DataFrame({
                'Generation': range(len(history)),
                'Fitness Score': history
            })
            st.line_chart(chart_df.set_index('Generation'), use_container_width=True)
            st.caption("Lower fitness scores indicate better solutions")

if __name__ == "__main__":
    main()
