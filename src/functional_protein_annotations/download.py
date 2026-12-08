"""Download reference files once into the data folder."""

from pathlib import Path

import requests


def download_file(url: str, path: str | Path, overwrite: bool = False) -> Path:
    """Download `url` to `path` unless the file already exists."""
    path = Path(path)
    if path.exists() and not overwrite:
        print(f"Using existing {path.name}")
        return path
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        tmp = path.with_suffix(path.suffix + ".part")
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):  # 1 MB at a time
                f.write(chunk)
    tmp.replace(path)
    print(f"Downloaded {path.name}")
    return path
