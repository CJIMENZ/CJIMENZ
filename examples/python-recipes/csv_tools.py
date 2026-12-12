"""Read, filter, and export local CSV files without importing Tkinter."""

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile


@dataclass(frozen=True)
class Table:
    columns: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]

    def search(self, query: str, column: str | None = None) -> "Table":
        if column is not None and column not in self.columns:
            raise ValueError(f"Unknown column {column!r}.")
        if not query:
            return self

        text = query.casefold()
        if column is None:
            matches = (row for row in self.rows if any(text in cell.casefold() for cell in row))
        else:
            index = self.columns.index(column)
            matches = (row for row in self.rows if text in row[index].casefold())
        return Table(self.columns, tuple(matches))


def read_csv(path: Path) -> Table:
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        columns = tuple(next(reader, ()))
        if not columns or any(not column.strip() for column in columns):
            raise ValueError("The first row must contain a name for every column.")
        if len(set(columns)) != len(columns):
            raise ValueError("Column names must be unique.")

        rows = []
        for row in reader:
            if not row:
                continue
            if len(row) != len(columns):
                raise ValueError(
                    f"A record ending on line {reader.line_num} has {len(row)} fields. "
                    f"The header has {len(columns)}."
                )
            rows.append(tuple(row))
        return Table(columns, tuple(rows))


def write_csv(path: Path, table: Table, *, source: Path | None = None) -> None:
    if source is not None and (
        path.resolve() == source.resolve()
        or (source.exists() and path.exists() and path.samefile(source))
    ):
        raise ValueError("Choose an export path different from the input file.")

    temporary_path = None
    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=path.parent,
            delete=False,
        ) as output:
            temporary_path = Path(output.name)
            writer = csv.writer(output)
            writer.writerow(table.columns)
            writer.writerows(table.rows)
        temporary_path.replace(path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Search a local CSV and summarize the matches.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--query", default="", help="Case-insensitive substring to find.")
    parser.add_argument("--column", help="Search only this exact column name.")
    parser.add_argument("--export", type=Path, help="Write all matching records to a new CSV.")
    args = parser.parse_args()

    try:
        table = read_csv(args.input)
        matches = table.search(args.query, args.column)
        if args.export:
            if args.export.exists() or args.export.is_symlink():
                raise ValueError("Export path already exists. Choose a new file name.")
            write_csv(args.export, matches, source=args.input)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"{error}\n")

    print(json.dumps({"rows": len(table.rows), "matches": len(matches.rows), "columns": table.columns}))


if __name__ == "__main__":
    main()
