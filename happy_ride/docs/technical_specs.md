# Technical Specifications

## Architecture

The system consists of five main modules:

1. **Data Processor** - Handles data ingestion and validation
2. **Route Optimizer** - Implements CVRP algorithm using OR-Tools
3. **Student Assigner** - Assigns students to optimized routes
4. **Visualizer** - Creates tube map style visualizations
5. **Reporter** - Generates output files and statistics

## Dependencies

- ortools: Route optimization
- pandas: Data processing
- matplotlib: Visualizations
- pyyaml: Configuration files
