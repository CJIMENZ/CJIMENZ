"""Small regression set. Expected citations identify exact one-based line ranges."""

from retrieve import EXAMPLES, Index, answer, read_folder

EXPECTED = [
    ("Where do I return borrowed lanterns?", "returns.txt:L1-L2"),
    ("Return compasses", "returns.txt:L4-L5"),
    ("Where do I put the charging cable?", "returns.txt:L1-L2"),
    ("repair workshop Saturdays", "workshop.txt:L1-L2"),
    ("Where are spare lanterns stored?", "workshop.txt:L4-L5"),
    ("water seedlings", "garden.txt:L1-L2"),
    ("seed exchange", "garden.txt:L4-L5"),
    ("Where do I return borrowed tents?", None),
    ("lanterns compasses", None),  # terms occur in separate passages
    ("What is the weather?", None),
]


def main():
    index = Index(read_folder(EXAMPLES))
    correct = 0
    for query, expected in EXPECTED:
        result = answer(index, query)
        actual = result.citation if result else None
        if actual == expected:
            correct += 1
        else:
            print(f"{query!r} expected {expected!r}, got {actual!r}")
    print(f"{correct}/{len(EXPECTED)} expected outcomes")
    raise SystemExit(int(correct != len(EXPECTED)))


if __name__ == "__main__":
    main()
