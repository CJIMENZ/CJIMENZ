import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from retrieve import EXAMPLES, Index, Passage, answer, chunks, read_folder


class RetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = Index(read_folder(EXAMPLES))

    def test_exact_lines(self):
        self.assertGreaterEqual(len(self.index.passages), 6)
        for p in self.index.passages:
            lines = (EXAMPLES / p.source).read_text(encoding="utf-8").splitlines()
            self.assertEqual(p.text, "\n".join(lines[p.first - 1:p.last]))

    def test_windows(self):
        rows = list(chunks("demo.txt", "\nA\nB\nC\nD\nE\n\nF", width=3))
        self.assertEqual([(p.first, p.last) for p in rows], [(2, 4), (4, 6), (8, 8)])
        self.assertEqual(rows[1].text, "C\nD\nE")
        with self.assertRaises(ValueError):
            list(chunks("demo.txt", "A", width=1))

    def test_ranking_and_tie_order(self):
        index = Index(Passage(s, 1, 1, t) for s, t in [
            ("z", "Berries"), ("a", "berries"), ("b", "berries and grapes")])
        self.assertEqual([p.source for p in index.search("BERRIES!")], ["a", "z", "b"])
        self.assertEqual(len(index.search("berries", limit=1)), 1)
        with self.assertRaises(ValueError):
            index.search("berries", limit=0)

    def test_abstain_without_calling_selector(self):
        for q in ("", "where is the", "???", "lanterns tent", "shelf compass"):
            self.assertIsNone(answer(self.index, q, lambda *_: self.fail(q)))
        self.assertIsNone(answer(Index([]), "anything"))

    def test_selector_can_only_choose_an_existing_extract(self):
        def select(query, options):
            return next(i for i, text in enumerate(options) if "seven" in text)
        self.assertEqual(answer(self.index, "lanterns", select).citation, "workshop.txt:L4-L5")
        for bad in (-1, 999, True, None, "made-up answer"):
            self.assertIsNone(answer(self.index, "lanterns", lambda *_: bad))

    def test_file_scope(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("one.txt", "skip.md", ".hidden.txt"):
                (root / name).write_text("café", encoding="utf-8")
            (root / "sub").mkdir()
            (root / "sub" / "two.txt").write_text("café", encoding="utf-8")
            self.assertEqual(Index(read_folder(root)).search("CAFÉ"),
                             [Passage("one.txt", 1, 1, "café")])
            with self.assertRaises(NotADirectoryError):
                list(read_folder(root / "absent"))

    def test_read_failures_are_distinct_from_no_match(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertIsNone(answer(Index(read_folder(root)), "anything"))
            with patch.object(Path, "iterdir", side_effect=PermissionError):
                with self.assertRaises(PermissionError):
                    list(read_folder(root))
            (root / "bad.txt").write_bytes(b"\xff")
            with self.assertRaises(UnicodeDecodeError):
                list(read_folder(root))

    def test_symlink_is_skipped(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "original.md"
            target.write_text("sample", encoding="utf-8")
            try:
                (root / "alias.txt").symlink_to(target)
            except (OSError, NotImplementedError):
                self.skipTest("File symlinks are unavailable")
            self.assertEqual(list(read_folder(root)), [])


if __name__ == "__main__":
    unittest.main()
