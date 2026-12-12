"""Small, offline passage search with extractive answers. Python 3.10+."""

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
import json
from math import log, sqrt
from pathlib import Path
import re
import stat
from typing import Callable, Iterable, Iterator

EXAMPLES = Path(__file__).resolve().parent / "examples"
STOP = set("""
a an and are at be can do does for from how i in is it of on should
the to was we what when where which who with would you
""".split())


@dataclass(frozen=True)
class Passage:
    source: str
    first: int
    last: int
    text: str

    @property
    def citation(self) -> str:
        return f"{self.source}:L{self.first}-L{self.last}"


def chunks(source: str, text: str, width: int = 4) -> Iterator[Passage]:
    """Split at blank lines. Long paragraphs use one shared line per window."""
    if width < 2:
        raise ValueError("width must be at least two lines")
    lines = text.splitlines()
    first = 0
    for end in range(len(lines) + 1):
        if end < len(lines) and lines[end].strip():
            continue
        while first < end:
            last = min(first + width, end)
            yield Passage(source, first + 1, last, "\n".join(lines[first:last]))
            if last == end:
                break
            first = last - 1
        first = end + 1


def read_folder(folder: Path) -> Iterator[Passage]:
    if not folder.is_dir():
        raise NotADirectoryError(str(folder))
    # iterdir surfaces listing failures so they cannot look like empty search results.
    for path in sorted(folder.iterdir()):
        if path.name.startswith(".") or path.suffix != ".txt":
            continue
        if stat.S_ISREG(path.lstat().st_mode):
            yield from chunks(path.name, path.read_text(encoding="utf-8"))


def terms(text: str) -> Counter:
    return Counter(word for word in re.findall(r"\w+", text.casefold()) if word not in STOP)


class Index:
    def __init__(self, passages: Iterable[Passage]):
        self.passages = list(passages)
        counts = [terms(p.text) for p in self.passages]
        frequency = Counter(t for row in counts for t in row)
        self.idf = {t: 1 + log((1 + len(counts)) / (1 + n)) for t, n in frequency.items()}
        self.rows = [self._unit(row) for row in counts]

    def _unit(self, counts: Counter) -> dict[str, float]:
        weights = {t: (1 + log(n)) * self.idf[t] for t, n in counts.items()}
        norm = sqrt(sum(w * w for w in weights.values()))
        return {t: w / norm for t, w in weights.items()}

    def search(self, query: str, limit: int = 3) -> list[Passage]:
        if limit < 1:
            raise ValueError("limit must be positive")
        wanted = terms(query)
        if not wanted or not wanted.keys() <= self.idf.keys():
            return []
        vector = self._unit(wanted)
        scored = []
        for passage, row in zip(self.passages, self.rows):
            # Demand complete lexical coverage before ranking by cosine similarity.
            if vector.keys() <= row.keys():
                score = sum(weight * row[t] for t, weight in vector.items())
                scored.append((score, passage))
        scored.sort(key=lambda pair: (-pair[0], pair[1].citation))
        return [p for _, p in scored[:limit]]


# A local model may choose a zero-based index from the text options or abstain.
Selector = Callable[[str, tuple[str, ...]], int | None]


def answer(index: Index, query: str, select: Selector | None = None) -> Passage | None:
    hits = index.search(query)
    if not hits:
        return None
    choice = 0 if select is None else select(query, tuple(p.text for p in hits))
    if type(choice) is not int or not 0 <= choice < len(hits):
        return None
    return hits[choice]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--docs", type=Path, default=EXAMPLES, help="folder of UTF-8 .txt files")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = answer(Index(read_folder(args.docs)), args.query)
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps({"match": asdict(result) if result else None}, ensure_ascii=False))
    elif result:
        print(f"{result.text}\n[{result.citation}]")
    else:
        print("No matching passage.")


if __name__ == "__main__":
    main()
