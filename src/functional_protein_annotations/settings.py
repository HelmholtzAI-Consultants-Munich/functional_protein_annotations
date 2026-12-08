"""Analysis settings shared between the notebooks, stored as JSON in the data folder."""

import json
from dataclasses import asdict, dataclass, fields, replace

from .environment import Paths


@dataclass
class Settings:
    input_file: str  # file name inside the input folder
    id_column: str  # column with the RefSeq WP_ protein IDs
    sheet: str | None = None  # Excel sheet; None for CSV/TSV
    genome_id: str | None = None  # BV-BRC genome, set in 01_the_seed
    entrez_email: str | None = None  # e-mail for NCBI E-utilities, set in 02_download_NCBI

    @property
    def output_prefix(self) -> str:
        """Prefix of all output files, always derived from the input file name (not stored)."""
        return self.input_file.rsplit(".", 1)[0].replace(" ", "_")

    def summary(self) -> str:
        values = {**asdict(self), "output_prefix": self.output_prefix}
        return "\n".join(f"{k:>14}: {v}" for k, v in values.items())


def save_settings(paths: Paths, settings: Settings) -> None:
    paths.settings_file.write_text(json.dumps(asdict(settings), indent=2))


def load_settings(paths: Paths) -> Settings:
    if not paths.settings_file.exists():
        raise FileNotFoundError(
            f"No settings found at {paths.settings_file}. "
            "Select the input file and ID column in 01_the_seed first (run the selection cell and click 'Save settings')."
        )
    data = json.loads(paths.settings_file.read_text())
    known = {f.name for f in fields(Settings)}
    return Settings(**{k: v for k, v in data.items() if k in known})


def update_settings(paths: Paths, **changes) -> Settings:
    """Change single values (e.g. genome_id) and save the settings again.

    `output_prefix` cannot be set: it always follows `input_file`.
    """
    settings = replace(load_settings(paths), **changes)
    save_settings(paths, settings)
    return settings
