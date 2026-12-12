"""Report definitions and data adapters shared by the Streamlit app and CLI."""

import argparse
from contextlib import closing
import csv
from dataclasses import dataclass
import io
import os
import re
import sqlite3

from demo_data import RECORDS


MAX_ROWS = 500
REPORT_LABELS = {"details": "Task details", "summary": "Area summary"}
SNOWFLAKE_CONNECTION = "SQL_EXPLORER_SNOWFLAKE_CONNECTION"
IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z_0-9]{0,254}")


class ExplorerError(Exception):
    """A user-facing configuration or data source error."""


@dataclass(frozen=True)
class Report:
    sql: str
    params: tuple[str]
    columns: tuple[str, ...]
    limit: int


@dataclass(frozen=True)
class Result:
    columns: tuple[str, ...]
    rows: tuple[tuple[object, ...], ...]
    truncated: bool

    def as_csv(self) -> str:
        output = io.StringIO(newline="")
        writer = csv.writer(output)
        writer.writerow(self.columns)
        writer.writerows(self.rows)
        return output.getvalue()


def build_report(key: str, area: str, limit: int, relation: str = "demo_tasks") -> Report:
    if type(limit) is not int or not 1 <= limit <= MAX_ROWS:
        raise ValueError(f"Row limit must be between 1 and {MAX_ROWS}.")
    names = relation.split(".")
    if len(names) not in (1, 3) or any(not IDENTIFIER.fullmatch(name) for name in names):
        raise ValueError("Use a simple table name or unquoted DATABASE.SCHEMA.VIEW.")

    # User input becomes a bound value. Escaping LIKE operators keeps the search literal.
    needle = area.strip().replace("!", "!!").replace("%", "!%").replace("_", "!_")
    where = "WHERE LOWER(area) LIKE LOWER(?) ESCAPE '!'"
    if key == "details":
        columns = ("work_id", "area", "status", "minutes", "opened_on")
        sql = f"SELECT {', '.join(columns)} FROM {relation}\n{where}\nORDER BY work_id"
    elif key == "summary":
        columns = ("area", "task_count", "total_minutes")
        sql = (
            f"SELECT area, COUNT(*) AS task_count, SUM(minutes) AS total_minutes FROM {relation}\n"
            f"{where}\nGROUP BY area\nORDER BY area"
        )
    else:
        raise ValueError("Choose a known report.")
    # The validated integer cap is one higher so the UI can say when results were truncated.
    return Report(f"{sql}\nLIMIT {limit + 1}", (f"%{needle}%",), columns, limit)


def fetch_report(cursor, report: Report) -> Result:
    cursor.execute(report.sql, report.params)
    rows = tuple(tuple(row) for row in cursor.fetchmany(report.limit + 1))
    return Result(report.columns, rows[:report.limit], len(rows) > report.limit)


def run_demo(key: str, area: str, limit: int) -> tuple[Report, Result]:
    report = build_report(key, area, limit)
    with closing(sqlite3.connect(":memory:")) as connection:
        connection.execute(
            "CREATE TABLE demo_tasks "
            "(work_id INTEGER PRIMARY KEY, area TEXT, status TEXT, minutes INTEGER, opened_on TEXT)"
        )
        connection.executemany("INSERT INTO demo_tasks VALUES (?, ?, ?, ?, ?)", RECORDS)
        connection.commit()
        connection.execute("PRAGMA query_only = ON")
        with closing(connection.cursor()) as cursor:
            return report, fetch_report(cursor, report)


def run_snowflake(key: str, area: str, limit: int) -> tuple[Report, Result]:
    env_names = (
        SNOWFLAKE_CONNECTION,
        "SQL_EXPLORER_SNOWFLAKE_ROLE",
        "SQL_EXPLORER_SNOWFLAKE_WAREHOUSE",
        "SQL_EXPLORER_SNOWFLAKE_VIEW",
    )
    values = {name: os.environ.get(name, "").strip() for name in env_names}
    missing = [name for name, value in values.items() if not value]
    if missing:
        raise ExplorerError(f"Set these environment variables before running Snowflake. {', '.join(missing)}.")
    profile, role, warehouse, relation = values.values()
    if relation.count(".") != 2:
        raise ExplorerError("Set the Snowflake view to DATABASE.SCHEMA.VIEW.")
    report = build_report(key, area, limit, relation)

    try:
        from snowflake import connector
    except ImportError:
        raise ExplorerError("Install requirements-snowflake.txt to use Snowflake.") from None

    try:
        with closing(
            connector.connect(
                connection_name=profile,
                role=role,
                warehouse=warehouse,
                paramstyle="qmark",
                login_timeout=10,
                network_timeout=30,
                session_parameters={
                    "QUERY_TAG": "sql-explorer",
                    "STATEMENT_TIMEOUT_IN_SECONDS": 20,
                    "STATEMENT_QUEUED_TIMEOUT_IN_SECONDS": 20,
                },
            )
        ) as connection:
            with closing(connection.cursor()) as cursor:
                cursor.execute("USE SECONDARY ROLES NONE")
                return report, fetch_report(cursor, report)
    except connector.Error:
        raise ExplorerError(
            "The Snowflake report failed. Check the local profile, role, warehouse, and view grants."
        ) from None


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a synthetic SQLite report and print CSV.")
    parser.add_argument("--report", choices=REPORT_LABELS, default="details")
    parser.add_argument("--area", default="", help="Find areas containing this phrase.")
    parser.add_argument("--limit", type=int, default=100)
    args = parser.parse_args()
    try:
        _, result = run_demo(args.report, args.area, args.limit)
    except ValueError as error:
        parser.error(str(error))
    print(result.as_csv(), end="")


if __name__ == "__main__":
    main()
