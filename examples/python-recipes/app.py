"""Desktop entry point for the CSV search tool."""

import csv
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from csv_tools import Table, read_csv, write_csv


PREVIEW_ROWS = 200


class CsvWindow(ttk.Frame):
    def __init__(self, root: tk.Tk) -> None:
        super().__init__(root, padding=16)
        self.pack(fill="both", expand=True)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        self.source: Path | None = None
        self.table = Table((), ())
        self.matches = self.table
        self.filename = tk.StringVar(value="Choose a CSV file to begin.")
        self.query = tk.StringVar()
        self.status = tk.StringVar()

        toolbar = ttk.Frame(self)
        toolbar.grid(row=0, column=0, sticky="ew")
        toolbar.columnconfigure(1, weight=1)
        ttk.Button(toolbar, text="Open CSV…", command=self.open_file).grid(row=0, column=0)
        ttk.Label(toolbar, textvariable=self.filename).grid(row=0, column=1, sticky="w", padx=12)
        self.export_button = ttk.Button(
            toolbar, text="Export matches…", command=self.save_matches, state="disabled"
        )
        self.export_button.grid(row=0, column=2)

        filters = ttk.Frame(self)
        filters.grid(row=1, column=0, sticky="ew", pady=(14, 10))
        filters.columnconfigure(1, weight=1)
        ttk.Label(filters, text="Search").grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.search_box = ttk.Entry(filters, textvariable=self.query, state="disabled")
        self.search_box.grid(row=0, column=1, sticky="ew")
        self.column_picker = ttk.Combobox(filters, state="disabled", width=23)
        self.column_picker.grid(row=0, column=2, padx=(10, 0))
        self.column_picker.bind("<<ComboboxSelected>>", self.refresh)

        ttk.Label(self, textvariable=self.status).grid(row=2, column=0, sticky="w", pady=(0, 8))
        preview = ttk.Frame(self)
        preview.grid(row=3, column=0, sticky="nsew")
        preview.columnconfigure(0, weight=1)
        preview.rowconfigure(0, weight=1)
        self.grid_view = ttk.Treeview(preview, show="headings")
        self.grid_view.grid(row=0, column=0, sticky="nsew")
        x_scroll = ttk.Scrollbar(preview, orient="horizontal", command=self.grid_view.xview)
        y_scroll = ttk.Scrollbar(preview, orient="vertical", command=self.grid_view.yview)
        x_scroll.grid(row=1, column=0, sticky="ew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        self.grid_view.configure(xscrollcommand=x_scroll.set, yscrollcommand=y_scroll.set)
        self.query.trace_add("write", self.refresh)

    def open_file(self) -> None:
        selected = filedialog.askopenfilename(
            parent=self, filetypes=[("CSV files", "*.csv"), ("All files", "*")]
        )
        if not selected:
            return
        path = Path(selected)
        try:
            table = read_csv(path)
        except (OSError, ValueError, csv.Error) as error:
            messagebox.showerror("Could not open CSV", str(error), parent=self)
            return

        self.source = path
        self.table = table
        self.filename.set(path.name)
        self.search_box.configure(state="normal")
        self.export_button.configure(state="normal")
        self.column_picker.configure(
            values=("Every column", *(f"In {name}" for name in table.columns)), state="readonly"
        )
        self.column_picker.current(0)
        column_ids = tuple(f"column_{index}" for index in range(len(table.columns)))
        self.grid_view.configure(columns=column_ids)
        for column_id, name in zip(column_ids, table.columns):
            self.grid_view.heading(column_id, text=name, anchor="w")
            self.grid_view.column(column_id, width=150, minwidth=80, anchor="w")
        self.query.set("")
        self.search_box.focus_set()

    def refresh(self, *_event: object) -> None:
        selected = self.column_picker.current()
        column = self.table.columns[selected - 1] if selected > 0 else None
        self.matches = self.table.search(self.query.get(), column)
        children = self.grid_view.get_children()
        if children:
            self.grid_view.delete(*children)
        for row in self.matches.rows[:PREVIEW_ROWS]:
            self.grid_view.insert("", "end", values=row)
        self.grid_view.yview_moveto(0)
        count = len(self.matches.rows)
        label = f"{count:,} of {len(self.table.rows):,} rows match"
        if count > PREVIEW_ROWS:
            label += f" · Showing first {PREVIEW_ROWS:,}"
        self.status.set(label)

    def save_matches(self) -> None:
        if self.source is None:
            return
        selected = filedialog.asksaveasfilename(
            parent=self,
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile=f"{self.source.stem}-matches.csv",
        )
        if not selected:
            return
        path = Path(selected)
        try:
            write_csv(path, self.matches, source=self.source)
        except (OSError, ValueError, csv.Error) as error:
            messagebox.showerror("Could not export CSV", str(error), parent=self)
            return
        messagebox.showinfo("Export complete", f"Saved {len(self.matches.rows):,} rows.", parent=self)


def main() -> None:
    root = tk.Tk()
    root.title("CSV Search")
    root.geometry("900x550")
    root.minsize(500, 330)
    CsvWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
