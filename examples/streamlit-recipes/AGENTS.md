# Working in Streamlit recipes

- Run `python -m unittest discover -s tests -v` after installing `requirements.txt`.
- Keep report definitions and adapter behavior in `reports.py`, synthetic records in `demo_data.py`, and form and result rendering in `app.py`.
- Add reports as reviewed SELECT templates with bound values. Keep new sources optional and use a read-only role. Mock connector interactions in tests and keep credentials and real results out of the repository.

## Copy prompt

> Adapt this recipe into a report explorer for [domain]. Preserve the runnable SQLite demo and generate synthetic records. Add [approved reports] as parameterized SELECT templates against both the demo schema and [approved view]. Update the setup, tests, and expected demo results. Run the local tests with the connector mocked.
