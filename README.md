# Functional protein annotations

An example notebook that annotates bacterial proteins (RefSeq `WP_` IDs) with functional categories from
The Seed (BV-BRC subsystems), TIGRFAM, KEGG, COG and GO.

## Run in Google Colab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/HelmholtzAI-Consultants-Munich/functional_protein_annotations/blob/main/notebooks/functional_protein_annotations.ipynb)

All steps are in one notebook, `notebooks/functional_protein_annotations.ipynb`. Its first code cell installs
this repository and mounts your Google Drive (allow the access when asked). All files are stored in
`MyDrive/functional_protein_annotations/`:

```
MyDrive/functional_protein_annotations/
├── input/   # put your protein list (Excel, CSV or TSV) here
├── data/    # settings.json, WP_ ID list, downloaded reference files and intermediate tables
└── output/  # final Excel file: your protein list with all functional annotations
```

1. Run the first code cell once so the folders are created, then upload your protein list to
   `MyDrive/functional_protein_annotations/input/` (Drive web page or the Colab file browser).
2. Run the selection cell: choose the **input file**, the **Excel sheet** and the **ID column** from the
   dropdowns (the column with the most `WP_` IDs is preselected) and click **Save settings**. This writes
   `data/settings.json` and the list of unique `WP_` IDs `data/<prefix>_wp_ids.txt`.
3. Run the remaining cells from top to bottom. Fill in the forms on the way: your **e-mail address** for
   NCBI, the **search terms** for the genome and the **`genome_id`** (see [Settings](#settings)).
4. The result is written to `output/<prefix>_functional_annotation.xlsx`.

All output files start with the input file name, so results of different input files do not overwrite
each other. If you want to analyse new data, use a new input file with a different name.

## Local installation

Requires [uv](https://docs.astral.sh/uv/). Python 3.13 is installed automatically by uv if missing.

```bash
git clone https://github.com/HelmholtzAI-Consultants-Munich/functional_protein_annotations.git
cd functional_protein_annotations
uv sync                 # creates .venv with all dependencies and this package (incl. ipykernel)
```

Open the notebook in VS Code / Jupyter and select the `.venv` kernel, or run:

```bash
uv run --with jupyter jupyter lab
```

Locally, the folders `input/`, `data/` and `output/` in the repository root are used (both ignored by git) and
created automatically.

## Notebook sections

1. **Select the input data** – choose the input file, sheet and ID column
2. **Settings** – e-mail address for NCBI E-utilities
3. **The Seed** – find the genome, build the BV-BRC ↔ `WP_` ID mapping
   (`data/features_wp_<genome_id>.tsv`), determine The Seed subsystems
4. **KEGG** – KEGG pathways of the genome, mapped with the same BV-BRC ↔ `WP_` ID mapping
5. **Download NCBI protein records** – TIGRFAM, COG and GO hits for the `WP_` IDs of the input data
6. **TIGRFAM**, **COG**, **GO** – add roles, categories and terms to the hits
7. **Combine all data** – add all annotations to the input data and save it to `output/` (both as long and wide format)

Each section also writes its table to `data/<prefix>_results_<database>_clean.tsv` for inspection.
All annotations are also converted to a wide format with one row per `WP_` ID (columns `<column>_1`,
`<column>_2`, … for proteins with several annotations, `data/<prefix>_results_<database>_clean_wide.tsv`). The output file exists both in a long and wide
(`_wide`).

## Settings

All values are set with forms / dropdowns in the notebook and stored in `data/settings.json`:

| Setting | Set in | Example value | Meaning |
|---|---|---|---|
| input file, sheet, ID column | Select the input data | `my_proteins.xlsx`, `Tabelle1`, `Majority protein IDs` | Your protein list; the first `WP_` ID in each cell of the ID column is extracted into a `wp_id` column, which is used to join all annotations |
| output prefix | derived from the input file name, cannot be set | `my_proteins` | Prefix of all files in `data/` and `output/` |
| `search_terms` | The Seed (not saved) | `Staphylococcus aureus Newman` | Words that must all appear in the BV-BRC genome name |
| `genome_id` | The Seed | `426430.67` | BV-BRC genome to use. Pick one from the printed `refseq_counts` table with many RefSeq features (`n_refseq_features`) |
| `entrez_email` | Settings | `name@institute.de` | Your e-mail address, required by NCBI E-utilities (saved after the first run) |

Reference files (CDD, TIGRFAM roles, COG definitions) are downloaded once to `data/` and reused.

The shared code (paths, settings, input selection, `WP_` ID extraction, BV-BRC queries) is in
`src/functional_protein_annotations/`.
