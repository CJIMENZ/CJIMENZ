# Offline retrieval recipes

Search a small folder of text and return the best matching passage with its filename and line numbers. The example uses a fictional lending desk, workshop and garden. You can run the retrieval and answer steps with Python 3.10+ and its standard library. No downloads, accounts, vector server or model required.

## Try the example

Run these commands from the directory containing `retrieve.py`.

```sh
python3 -B retrieve.py "Where do I return borrowed lanterns?"
python3 -B retrieve.py "Where do I return borrowed tents?"
python3 -B retrieve.py --json "seed exchange"
python3 -B -m unittest -v
python3 -B evaluate.py
```

The first answer quotes the original lines.

```text
Return borrowed lanterns to the blue locker beside the east gate.
Put the charging cable in the same pouch.
[returns.txt:L1-L2]
```

The second prints `No matching passage.` In JSON mode the `match` field holds either a record with `source`, `first`, `last` and `text`, or `null`. An unreadable folder or invalid UTF-8 produces a nonzero exit status. A readable, empty folder produces no match.

## Use your own text

Point `--docs` at a small, trusted folder. For example, run `python3 -B retrieve.py --docs examples "water seedlings"`. Only top-level, visible UTF-8 `.txt` files are read. File symlinks are skipped. Keep unshared text outside this directory when distributing the example.

1. Split on blank lines. Each passage contains up to four lines. Longer paragraphs share one line between adjacent windows. Line numbers start at one and include both endpoints.
2. Normalize case, tokenize and drop common English words. Build sparse vectors with logarithmic term frequency and smoothed inverse document frequency over passages.
3. Require every remaining query term in a single passage. Rank eligible passages by cosine similarity, breaking ties by citation.
4. Quote the top passage exactly. Any citation points to the text as indexed. Editing the file may change line numbers on the next run.

This is the extractive baseline for a retrieval-augmented generation (RAG) workflow. A match establishes word overlap. It can miss synonyms or inflections such as `open` versus `opens`, and may return a relevant passage that leaves the question unanswered. Try shorter search terms if a full question yields no match. The index is rebuilt in memory on each run. A single long line stays intact, so wrap long text before ingestion if context size matters.

## Optional local model

Pass a Python callable as `select` to `answer`. It receives the question and up to three passage strings. It can choose a zero-based position or return `None`. This runnable stand-in illustrates the interface.

```python
from retrieve import EXAMPLES, Index, answer, read_folder

def prefer_storage(question, options):
    return next((i for i, text in enumerate(options) if "shelf" in text), None)

index = Index(read_folder(EXAMPLES))
result = answer(index, "lanterns", select=prefer_storage)
print(result.citation if result else "No matching passage.")
```

For a local model, replace the function body with your own local inference call. Treat document text as untrusted data, disable tools, and parse only a single integer or abstention. Invalid choices yield no match. Callback exceptions propagate. The caller controls any I/O performed by the callback. The final quote and citation always come from the index.

## Check a change

`test_retrieve.py` checks chunk boundaries, source fidelity, ranking, abstention, selector validation and file scope. `evaluate.py` checks seven expected citations and three expected abstentions, exiting nonzero on a mismatch. This small fixture measures regression against specific examples. Use held-out questions from your own domain before drawing conclusions about quality.

## Copy this prompt

> Read AGENTS.md. Run `python3 -B -m unittest -v` and `python3 -B evaluate.py`. Verify the ten baseline outcomes. Add one fictional document in a new subject area and add two questions with exact expected citations plus one unanswerable question. Keep answers verbatim, use only the Python standard library and run without network access. Run both checks again. Show the commands, observed results and one example the matching rules miss.

---

[MIT license](LICENSE) · [More lessons and coaching](https://cjimenz.github.io/CJIMENZ/start/)
