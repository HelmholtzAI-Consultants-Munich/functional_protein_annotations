"""Miscellaneous helpers."""

import pandas as pd

def to_wide(data: pd.DataFrame) -> pd.DataFrame:
    """One row per WP_ ID: the n-th annotation of a protein goes into columns `<column>_<n>`."""
    wide = data.copy()
    wide["idx"] = wide.groupby("wp_id").cumcount() + 1
    values = [col for col in data.columns if col != "wp_id"]
    wide = wide.pivot_table(index=["wp_id"], columns="idx", values=values, aggfunc="first")
    wide = wide.sort_index(axis=1, level=1)
    wide.columns = [f"{x}_{y}" for x, y in wide.columns]
    return wide.reset_index()