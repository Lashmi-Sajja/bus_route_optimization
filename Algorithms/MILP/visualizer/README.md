# Solver Visualizer

This standalone application visualizes the bus route optimization problem and its solution using NetworkX.

It will render a graph where stops are nodes and the final optimal routes are displayed as color-coded paths. It is also designed to parse solver logs to show a step-by-step view of how the solution improves over time.

## How to Run

Ensure you have the required libraries installed:
```bash
pip install streamlit networkx pandas
```

Run the Streamlit app:
```bash
streamlit run visualizer_app.py
```
