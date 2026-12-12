# Working on Agent Workroom

Start with `README.md` and `workroom.py`. Use Python 3.10+ and only the standard library. Keep the demo offline with synthetic inputs. Keep all state changes in the parent and leave workers as trusted functions returning one printable line. Preserve bounded inputs, preflight credit checks, timeout recovery, and current-round approval. Never pass exception details into the transcript.

Run `python -B -m unittest -v`, then `python -B workroom.py` and `python -B workroom.py --stuck check --json`. Verify that the second run progresses after a timeout, charges the failed turn and withholds approval. Keep README examples consistent with any behavior changes.

## Copyable prompt

> Extend this offline workroom with one new synthetic venue. Keep the existing example as the default. Add a test showing the new venue can be proposed and evaluated, and a test showing that a missing review still prevents approval. Use only the standard library and local processes. Preserve the deadline, context, attempt and credit limits. Run the existing and new tests, demonstrate the stalled checker, then summarize what changed and what you verified. Do not publish or connect to any external service.
