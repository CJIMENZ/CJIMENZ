import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from csv_tools import Table, read_csv, write_csv


class CsvToolsTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.source = self.directory / "example.csv"

    def test_read_handles_bom_commas_and_multiline_fields(self):
        self.source.write_text('Item,Note\n"Clip, large","Line one\nLine two"\n', encoding="utf-8-sig")
        table = read_csv(self.source)
        self.assertEqual(table, Table(("Item", "Note"), (("Clip, large", "Line one\nLine two"),)))

    def test_search_is_case_insensitive_and_can_use_one_column(self):
        table = Table(("Item", "Note"), (("Straße", "Open"), ("Door", "Straße")))
        self.assertEqual(table.search("STRASSE").rows, table.rows)
        self.assertEqual(table.search("STRASSE", "Item").rows, (table.rows[0],))
        self.assertEqual(table.search("").rows, table.rows)
        self.assertEqual(table.search("missing").rows, ())
        with self.assertRaisesRegex(ValueError, "Unknown column"):
            table.search("Open", "Status")

    def test_rejects_blank_header_duplicate_header_and_wrong_width(self):
        for content in ("", "Item,\n", "Item,Item\n", "Item,Note\nClip\n"):
            with self.subTest(content=content):
                self.source.write_text(content, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_csv(self.source)

    def test_rejects_malformed_quoting(self):
        self.source.write_text('Item,Note\nClip,"unclosed\n', encoding="utf-8")
        with self.assertRaises(csv.Error):
            read_csv(self.source)

    def test_export_round_trip_and_header_only_result(self):
        table = Table(("Item", "Note"), (("Clip", "one,two"),))
        destination = self.directory / "export.csv"
        write_csv(destination, table)
        self.assertEqual(read_csv(destination), table)
        write_csv(destination, table.search("missing"))
        self.assertEqual(read_csv(destination), Table(table.columns, ()))
        self.assertEqual({file.name for file in self.directory.iterdir()}, {"export.csv"})

    def test_refuses_to_export_over_the_source(self):
        self.source.write_text("Item\nClip\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "different from the input"):
            write_csv(self.source, read_csv(self.source), source=self.source)

    def test_cli_exports_beyond_preview_and_preserves_existing_files(self):
        self.source.write_text("Item\n" + "Clip\n" * 201 + "Tape\n", encoding="utf-8")
        destination = self.directory / "matches.csv"
        script = Path(__file__).resolve().parents[1] / "csv_tools.py"
        command = [sys.executable, "-I", "-B", str(script), str(self.source),
                   "--query", "clip", "--column", "Item", "--export", str(destination)]
        first = subprocess.run(command, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(first.stdout)["matches"], 201)
        self.assertEqual(len(read_csv(destination).rows), 201)
        destination.write_text("keep this", encoding="utf-8")
        repeat = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(repeat.returncode, 1)
        self.assertIn("already exists", repeat.stderr)
        self.assertEqual(destination.read_text(encoding="utf-8"), "keep this")
