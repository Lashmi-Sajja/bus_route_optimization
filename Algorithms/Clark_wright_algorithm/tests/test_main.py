import pandas as pd
from bus_optimisation.main import load_data

def test_load_data():
    """Tests the load_data function."""
    students_df, routes_df = load_data()
    assert isinstance(students_df, pd.DataFrame)
    assert isinstance(routes_df, pd.DataFrame)
    assert not students_df.empty
    assert not routes_df.empty
