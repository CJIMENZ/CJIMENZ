# Python recipes

## Search and export CSV rows

Find every task in one area and export the matches. The command line and the desktop window share one search function. You can try it with Python 3.10+ and the standard library.

Run these commands in the folder containing `csv_tools.py`. On Windows, use `py` if your installation uses the Python launcher.

```sh
python3 -m csv_tools examples/tasks.csv --query workshop --column Area
python3 -m csv_tools examples/tasks.csv --query workshop --export workshop-matches.csv
python3 -m unittest discover -s tests -v
```

Both searches find **3 of 6 tasks**. The second writes the header and all three matching records. Give the export a fresh filename on each run. The command line checks for existing files before writing. The tests run without a display or Tk.

Try `--column Status --query complete` in place of the area filter. You should get three completed tasks across two areas. Search ignores case. Column names must match exactly. Leave out `--column` to search all columns or omit `--query` to see all records.

## Use the desktop window

Run `python3 -m tkinter` to check that your installation includes Tk and has a graphical session. On Linux you may need an OS package such as `python3-tk`.

```sh
python3 app.py
```

Choose **Open CSV…**, select `examples/tasks.csv`, and search for `workshop`. Click **Export matches…** and choose a different file from the input. The preview shows up to 200 rows. Export includes every match.

## Bring a small file

Use comma-delimited UTF-8 with unique, nonblank headers and a consistent number of fields per record. UTF-8 BOMs and quoted multiline fields work. The app reads the whole file into memory. Exports preserve cell contents, including any spreadsheet formulas. Use trusted data and keep personal files outside this folder.

## Try this with a coding agent

> Read AGENTS.md. Add a command-line option for an exact, case-insensitive match in a selected column. Keep substring search as the default. Test that "shop" finds three Workshop tasks by default and zero in exact mode, while "workshop" finds three in both modes. Use the standard library and fictional data. Run `python3 -m unittest discover -s tests -v` and show the two search results.

---

[MIT license](LICENSE) · [More lessons and coaching](https://cjimenz.github.io/CJIMENZ/start/)
