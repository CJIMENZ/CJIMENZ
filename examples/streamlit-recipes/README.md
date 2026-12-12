# Streamlit recipes

## SQL Explorer

Run task details and area totals against an embedded SQLite demo. Filter by area, cap the number of rows, inspect the SQL, and download the result as CSV. Reports use parameterized SQL templates. The app opens on the local demo and runs a report when you submit the form.

### Run the demo

Use Python 3.11 or newer for the app. Run these commands in the directory containing `app.py` so Streamlit picks up the local settings. Create a virtual environment and activate it using your shell's activation command. The commands below show activation for Bash or Zsh. For PowerShell use `.venv\Scripts\Activate.ps1`.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open [http://127.0.0.1:8501](http://127.0.0.1:8501). Select **Area summary**, enter `workshop`, and click **Run report**. Expect 3 tasks and 120 total minutes. The demo runs offline after dependencies are installed.

### Command-line smoke and tests

```sh
python -m reports --report summary --area workshop
python -m unittest discover -s tests -v
```

The first command runs with Python 3.10+ and the standard library alone. Its CSV includes `Workshop,3,120`. Change `--area workshop` to `--area lobby` to see `Lobby,2,35`. Install the app dependencies before running the tests. The tests exercise SQLite, the Streamlit form, and the Snowflake connector boundary with a fake connection.

### Optional Snowflake source

Run `python -m pip install -r requirements-snowflake.txt` and create a named Snowflake Connector profile outside the repository using your approved authentication method. Configure an application role with `USAGE` on the selected warehouse, database and schema, plus `SELECT` on an approved view. Use a dedicated identity with least-privilege grants, including through role inheritance and PUBLIC. The adapter disables secondary roles for each session before it runs the selected query.

Set these environment variables in the shell that starts Streamlit. Each value below is illustrative.

| Variable | Example |
| --- | --- |
| `SQL_EXPLORER_SNOWFLAKE_CONNECTION` | `explorer_demo` |
| `SQL_EXPLORER_SNOWFLAKE_ROLE` | `EXPLORER_READ` |
| `SQL_EXPLORER_SNOWFLAKE_WAREHOUSE` | `EXPLORER_COMPUTE` |
| `SQL_EXPLORER_SNOWFLAKE_VIEW` | `DEMO_DB.FACILITIES.TASKS_READ` |

The view must use unquoted database, schema and view names. It must expose a unique `WORK_ID`, text `AREA` and `STATUS`, numeric `MINUTES`, and a date or ISO date text `OPENED_ON`. The app selects from this single configured view using the same reports as the SQLite demo. It binds filter values, limits output to at most 500 rows, and sets statement and queue timeouts. Keep Snowflake credentials in your local profile or an approved secret provider.

Restart Streamlit, choose **Snowflake** under **Data source**, and click **Run report** to use the warehouse. The adapter verification uses a fake driver. A live warehouse, its grants, and its view are prerequisites for an integration check.

[Snowflake Python Connector authentication and named profiles](https://docs.snowflake.com/en/developer-guide/python-connector/python-connector-connect)

Keep the app on loopback for local use. Anyone who can use the interface can run its reports with the configured profile. A live report can use warehouse credits. CSV downloads preserve cell values, so only open trusted results in spreadsheet software.

## Try this with a coding agent

> Read AGENTS.md. Add a report that groups tasks by status and sums their minutes. Keep the bound area filter and row limit. For Workshop the completed work should total 95 minutes and the open work 25 minutes. Add a test for both values, run `python -m unittest discover -s tests -v` and show the local CSV. Use the SQLite demo and mock all warehouse calls.

---

[MIT license](LICENSE) · [More lessons and coaching](https://cjimenz.github.io/CJIMENZ/start/)
