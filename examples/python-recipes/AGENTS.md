# Working in Python recipes

- Run `python -m unittest discover -s tests -v` from the directory containing `csv_tools.py`.
- Keep CSV parsing, filtering, and writing in `csv_tools.py` so it stays importable without Tk. Keep widget and file-dialog behavior in `app.py`.
- Use synthetic examples. Keep real input and export files out of the repository.

## Copy prompt

> Adapt this recipe for [desktop workflow]. Keep the searchable data and export logic usable from the command line and testable without Tk. Use Tkinter and the standard library unless the requested workflow needs another dependency. Include a small synthetic example, update the launch and verification steps, and run the headless tests.
