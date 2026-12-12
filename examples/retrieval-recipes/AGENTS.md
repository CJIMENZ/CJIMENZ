# Working on offline retrieval

- Keep the default path offline and compatible with Python 3.10+ using only the standard library. Keep local inference optional.
- Use only fictional fixtures. Do not read unrelated folders, fetch models, persist indexes or add credentials.
- Preserve exact source text and one-based, inclusive line ranges. Never substitute unrelated passages after a failed search. Keep I/O errors distinct from no matches.
- Extend `evaluate.py` with expected citations and negative cases when changing retrieval behavior. Update the example counts and disclose any changed behavior in the README.
- Run `python3 -B -m unittest -v`, `python3 -B evaluate.py` and the two README questions. Report actual results.

## Copy this prompt

> Add a synthetic case where two documents share a keyword. Test that a more specific query selects the right passage and a query with an unknown term returns no match. Preserve the cited lines and offline behavior. Run the checks and report any regressions.
