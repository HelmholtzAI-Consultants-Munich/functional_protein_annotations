# Functional protein annotations

Example notebooks that annotate bacterial proteins (RefSeq `WP_` IDs) with functional categories from
The Seed (BV-BRC subsystems), TIGRFAM, KEGG, COG and GO.

## Run in Google Colab

| Notebook | |
|---|---|
| `01_the_seed` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/HelmholtzAI-Consultants-Munich/functional_protein_annotations/blob/main/notebooks/01_the_seed.ipynb) |
| `02_download_NCBI` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/HelmholtzAI-Consultants-Munich/functional_protein_annotations/blob/main/notebooks/02_download_NCBI.ipynb) |
| `03_tigrfam` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/HelmholtzAI-Consultants-Munich/functional_protein_annotations/blob/main/notebooks/03_tigrfam.ipynb) |
| `04_KEGG` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/HelmholtzAI-Consultants-Munich/functional_protein_annotations/blob/main/notebooks/04_KEGG.ipynb) |
| `05_COG` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/HelmholtzAI-Consultants-Munich/functional_protein_annotations/blob/main/notebooks/05_COG.ipynb) |
| `06_GO` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/HelmholtzAI-Consultants-Munich/functional_protein_annotations/blob/main/notebooks/06_GO.ipynb) |
| `07_combine` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/HelmholtzAI-Consultants-Munich/functional_protein_annotations/blob/main/notebooks/07_combine_data.ipynb) |

The first code cell of every notebook installs this repository and mounts your Google Drive (allow the
access when asked). All files are stored in `MyDrive/functional_protein_annotations/`:

```
MyDrive/functional_protein_annotations/
├── input/   # put your protein list (Excel, CSV or TSV) here
└── data/    # settings.json, WP_ ID list, intermediate files and results
```

1. Run the first code cell of `01_the_seed` once so the folders are created, then upload your protein
   list to `MyDrive/functional_protein_annotations/input/` (Drive web page or the Colab file browser).
2. In `01_the_seed`, run the selection cell: choose the **input file**, the **Excel sheet** and the
   **ID column** from the dropdowns (the column with the most `WP_` IDs is preselected) and click
   **Save settings**. This writes `data/settings.json` and the list of unique `WP_` IDs
   `data/<prefix>_wp_ids.txt`.
3. Run the remaining notebooks in order (see [Run order](#run-order)). They read the saved settings.
   To analyse a different file, tick `change_settings` in the *Settings* cell of any notebook, run it,
   and save the new choice. However, to analyse new data, the easiest way is to just execute the notebooks
   in order. All output files start with the input file name, so results of different input files do not
   overwrite each other. If you want to analyse new data, use a new input file with a different name.

## Local installation

Requires [uv](https://docs.astral.sh/uv/). Python 3.13 is installed automatically by uv if missing.

```bash
git clone https://github.com/HelmholtzAI-Consultants-Munich/functional_protein_annotations.git
cd functional_protein_annotations
uv sync                 # creates .venv with all dependencies and this package (incl. ipykernel)
```

Open the notebooks in VS Code / Jupyter and select the `.venv` kernel, or run:

```bash
uv run --with jupyter jupyter lab
```

Locally, the folders `input/` and `data/` in the repository root are used (both ignored by git) and
created automatically.

## Run order

Notebooks write intermediate files to `data/` that later notebooks read, so run them in this order:

1. `01_the_seed.ipynb` – select the input data, find the genome, build the BV-BRC ↔ `WP_` ID mapping
   (`data/features_wp_<genome_id>.tsv`), determine The Seed subsystems
2. `02_download_NCBI.ipynb` – writes the `WP_` ID list of the input data and downloads TIGRFAM, COG
   and GO hits from NCBI for these IDs
3. `03_tigrfam.ipynb`, `04_KEGG.ipynb`, `05_COG.ipynb`, `06_GO.ipynb` – determine the respective annotations
   (any order)
4. `07_combine_data.ipynb` to add all functional annotations to the input file

## Settings

All values are set with forms / dropdowns in the notebooks and stored in `data/settings.json`:

| Setting | Set in | Example value | Meaning |
|---|---|---|---|
| input file, sheet, ID column | `01_the_seed` (or `change_settings` in any notebook) | `my_proteins.xlsx`, `Tabelle1`, `Majority protein IDs` | Your protein list; the first `WP_` ID in each cell of the ID column is extracted into a `wp_id` column, which is used to join all annotations |
| output prefix | derived from the input file name, cannot be set | `my_proteins` | Prefix of all output files in `data/` |
| `search_terms` | `01_the_seed` | `Staphylococcus aureus Newman` | Words that must all appear in the BV-BRC genome name |
| `genome_id` | `01_the_seed` (override in `04_KEGG`) | `426430.67` | BV-BRC genome to use. Pick one from the printed `refseq_counts` table with many RefSeq features (`n_refseq_features`) |
| `entrez_email` | `02_download_NCBI` | `name@institute.de` | Your e-mail address, required by NCBI E-utilities (saved after the first run) |

Reference files (CDD, TIGRFAM roles, COG definitions) are downloaded once to `data/` and reused.

The shared code (paths, settings, input selection, `WP_` ID extraction) is in
`src/functional_protein_annotations/`. `tigrfam_lookup.py` is a standalone script version of the
TIGRFAM lookup (`python tigrfam_lookup.py wp_ids.txt`) and is not used by the notebooks.
