"""Locate the folders for input, intermediate and output data, locally or on Google Drive (Colab)."""

import sys
from dataclasses import dataclass
from pathlib import Path

DRIVE_MOUNT = Path("/content/drive")
DRIVE_PROJECT = DRIVE_MOUNT / "MyDrive" / "functional_protein_annotations"


@dataclass(frozen=True)
class Paths:
    root: Path
    input_dir: Path  # the user's protein lists (Excel/CSV)
    data_dir: Path  # settings, reference downloads and intermediate result files
    output_dir: Path  # final result file with all annotations

    @property
    def settings_file(self) -> Path:
        return self.data_dir / "settings.json"


def setup_paths(root: str | Path | None = None) -> Paths:
    """Return the project folders and create them if needed.

    On Colab, Google Drive is mounted and MyDrive/functional_protein_annotations is used, so files
    persist between Colab sessions. Locally, the repo root is used.
    """
    if root is not None:
        root = Path(root)
    elif "google.colab" in sys.modules:
        from google.colab import drive

        drive.mount(str(DRIVE_MOUNT))
        root = DRIVE_PROJECT
    else:
        # find the local root (first directory that contains pyproject.toml)
        # else fall back to cwd
        cwd = Path.cwd().resolve()
        root = cwd
        for folder in [cwd, *cwd.parents]:
            if (folder / "pyproject.toml").exists():
                root = folder
                break

    paths = Paths(
        root=root, input_dir=root / "input", data_dir=root / "data", output_dir=root / "output"
    )
    for folder in (paths.input_dir, paths.data_dir, paths.output_dir):
        folder.mkdir(parents=True, exist_ok=True)
    print(f"Input files: {paths.input_dir}")
    print(f"Data files:  {paths.data_dir}")
    print(f"Output:      {paths.output_dir}")
    return paths
