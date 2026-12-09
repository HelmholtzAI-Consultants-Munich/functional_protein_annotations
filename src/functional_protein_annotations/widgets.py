"""Dropdowns to choose the input file, Excel sheet and ID column."""

from dataclasses import replace

import ipywidgets as w
import pandas as pd
from IPython.display import display

from .environment import Paths
from .input_data import INPUT_SUFFIXES, add_wp_id, count_wp_ids, is_excel, read_table, write_wp_ids
from .settings import Settings, load_settings, save_settings


def _input_files(paths: Paths) -> list[str]:
    return sorted(
        p.name
        for p in paths.input_dir.iterdir()
        if p.is_file() and p.suffix.lower() in INPUT_SUFFIXES and not p.name.startswith(("~$", "."))
    )


def select_input(paths: Paths) -> None:
    """Show dropdowns for input file, sheet and ID column and a button to save the choice.

    Saving writes `settings.json` and the WP_ ID list (`<prefix>_wp_ids.txt`) to the data folder.
    """
    try:
        previous = load_settings(paths)
    except (FileNotFoundError, ValueError, TypeError):
        previous = None

    style = {"description_width": "110px"}
    layout = w.Layout(width="600px")
    file_dd = w.Dropdown(description="Input file", style=style, layout=layout)
    refresh = w.Button(description="Refresh file list", icon="refresh")
    sheet_dd = w.Dropdown(description="Excel sheet", style=style, layout=layout)
    column_dd = w.Dropdown(description="ID column", style=style, layout=layout)
    info = w.HTML()
    save = w.Button(description="Save settings", button_style="success", icon="save")
    out = w.Output()

    state: dict[str, pd.DataFrame | None] = {"data": None}

    def set_options(dropdown, options, preferred=None):
        options = list(options)
        dropdown.options = options
        if preferred in options:
            dropdown.value = preferred
        elif options:
            dropdown.value = options[0]
        else:
            dropdown.value = None

    def load_files(*_):
        files = _input_files(paths)
        preferred = file_dd.value or (previous.input_file if previous else None)
        set_options(file_dd, files, preferred)
        if not files:
            info.value = (
                f"<b>No input files found.</b> Put an Excel/CSV file into <code>{paths.input_dir}</code> "
                "and click 'Refresh file list'."
            )

    def on_file(*_):
        if not file_dd.value:
            return
        path = paths.input_dir / file_dd.value
        same_as_previous = previous is not None and previous.input_file == file_dd.value
        if is_excel(path):
            sheets = pd.ExcelFile(path).sheet_names
            sheet_dd.disabled = False
            set_options(sheet_dd, sheets, previous.sheet if same_as_previous else None)
        else:
            sheet_dd.disabled = True
            set_options(sheet_dd, [])
        on_sheet()

    def on_sheet(*_):
        if not file_dd.value:
            return
        path = paths.input_dir / file_dd.value
        try:
            data = read_table(path, sheet_dd.value)
        except Exception as e:  # show the problem instead of a traceback in a callback
            state["data"] = None
            set_options(column_dd, [])
            info.value = f"<b>Could not read file:</b> {e}"
            return
        state["data"] = data
        # preselect the previous column, otherwise the column with most WP_ IDs
        counts = {col: count_wp_ids(data[col]) for col in data.columns}
        best = max(counts, key=counts.get) if counts and max(counts.values()) > 0 else None
        preferred = previous.id_column if previous and previous.id_column in counts else best
        set_options(column_dd, [str(c) for c in data.columns], preferred)
        on_column()

    def on_column(*_):
        data = state["data"]
        if data is None or column_dd.value is None:
            return
        n_wp = count_wp_ids(data[column_dd.value])
        info.value = f"{len(data)} rows, {n_wp} with a WP_ ID in column <i>{column_dd.value}</i>."

    def on_save(*_):
        out.clear_output()
        with out:
            data = state["data"]
            if data is None or column_dd.value is None:
                print("Select an input file and ID column first.")
                return
            settings = Settings(
                input_file=file_dd.value,
                id_column=column_dd.value,
                sheet=sheet_dd.value if not sheet_dd.disabled else None,
            )
            if previous is not None:  # keep genome and e-mail if already set
                settings = replace(
                    settings, genome_id=previous.genome_id, entrez_email=previous.entrez_email
                )
            save_settings(paths, settings)
            ids = write_wp_ids(
                add_wp_id(data, settings.id_column),
                paths.data_dir / f"{settings.output_prefix}_wp_ids.txt",
            )
            print(f"Saved settings to {paths.settings_file}:")
            print(settings.summary())
            print(f"Wrote {len(ids)} unique WP_ IDs to {settings.output_prefix}_wp_ids.txt")
            print("You can now run the next cells.")

    refresh.on_click(load_files)
    file_dd.observe(on_file, names="value")
    sheet_dd.observe(on_sheet, names="value")
    column_dd.observe(on_column, names="value")
    save.on_click(on_save)

    load_files()
    on_file()

    box = w.VBox([w.HBox([file_dd, refresh]), sheet_dd, column_dd, info, save, out])
    display(box)

