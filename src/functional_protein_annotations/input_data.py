"""Read the user's protein list and extract the RefSeq WP_ IDs."""

from pathlib import Path

import pandas as pd

from .environment import Paths
from .settings import Settings

WP_PATTERN = r"(WP_[\d.]+)"
INPUT_SUFFIXES = (".xlsx", ".xls", ".csv", ".tsv", ".txt")


def is_excel(path: str | Path) -> bool:
    return Path(path).suffix.lower() in (".xlsx", ".xls")


def read_table(path: str | Path, sheet: str | None = None) -> pd.DataFrame:
    path = Path(path)
    if is_excel(path):
        return pd.read_excel(path, sheet_name=sheet if sheet is not None else 0)
    sep = "," if path.suffix.lower() == ".csv" else "\t"
    return pd.read_csv(path, sep=sep)


def read_input(paths: Paths, settings: Settings) -> pd.DataFrame:
    """Read the selected input file and add a `wp_id` column."""
    data = read_table(paths.input_dir / settings.input_file, settings.sheet)
    return add_wp_id(data, settings.id_column)


def add_wp_id(data: pd.DataFrame, id_column: str) -> pd.DataFrame:
    """Add a `wp_id` column with the first WP_ ID found in `id_column`."""
    if id_column not in data.columns:
        raise KeyError(f"Column {id_column!r} not found. Available columns: {list(data.columns)}")
    wp_id = data[id_column].astype("string").str.extract(WP_PATTERN, expand=False)
    return data.assign(wp_id=wp_id)


def count_wp_ids(series: pd.Series) -> int:
    return int(series.astype("string").str.contains(r"WP_[\d.]+", na=False).sum())


def write_wp_ids(data: pd.DataFrame, path: str | Path) -> list[str]:
    """Write the unique WP_ IDs of `data` (one per line) and return them."""
    ids = data["wp_id"].dropna().drop_duplicates().tolist()
    Path(path).write_text("".join(f"{i}\n" for i in ids))
    return ids
