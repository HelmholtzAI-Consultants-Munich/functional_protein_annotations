"""Query the BV-BRC data API."""

import pandas as pd
import requests

BVBRC_API = "https://www.bv-brc.org/api"


def fetch_bvbrc(
    endpoint: str, genome_id: str, fields: list[str], sort: str = "+id", page_size: int = 10000
) -> pd.DataFrame:
    """Return all records of `endpoint` (e.g. "subsystem") for one genome.

    The results are fetched page by page; the stable sort keeps the pages consistent.
    """
    rows, offset = [], 0
    while True:
        query = (
            f"eq(genome_id,{genome_id})"
            f"&select({','.join(fields)})"
            f"&sort({sort})"
            f"&limit({page_size},{offset})"
        )
        r = requests.get(
            f"{BVBRC_API}/{endpoint}/?{query}", headers={"Accept": "application/json"}, timeout=300
        )
        r.raise_for_status()
        batch = r.json()
        rows.extend(batch)
        if len(batch) < page_size:
            break
        offset += page_size
    return pd.DataFrame(rows, columns=fields)
