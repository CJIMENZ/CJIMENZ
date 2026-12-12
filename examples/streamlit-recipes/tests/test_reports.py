import csv
import io
import os
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from reports import ExplorerError, SNOWFLAKE_CONNECTION, build_report, run_demo, run_snowflake


class ReportTest(unittest.TestCase):
    def test_demo_aggregates_and_exports_filtered_rows(self):
        _, result = run_demo("summary", "WORKSHOP", 10)
        self.assertEqual(result.rows, (("Workshop", 3, 120),))
        self.assertEqual(
            list(csv.reader(io.StringIO(result.as_csv()))),
            [["area", "task_count", "total_minutes"], ["Workshop", "3", "120"]],
        )

    def test_demo_honors_row_limit_and_preserves_column_names_for_no_matches(self):
        _, capped = run_demo("details", "", 2)
        self.assertEqual([row[0] for row in capped.rows], [101, 102])
        self.assertTrue(capped.truncated)
        _, exact = run_demo("details", "Lobby", 2)
        self.assertFalse(exact.truncated)
        _, empty = run_demo("details", "missing", 2)
        self.assertEqual(empty.rows, ())
        self.assertEqual(empty.as_csv().splitlines(), ["work_id,area,status,minutes,opened_on"])

    def test_filter_text_is_bound_and_wildcards_are_literal(self):
        phrase = "O'Brien 10%_!"
        report = build_report("details", phrase, 10)
        self.assertNotIn(phrase, report.sql)
        self.assertEqual(report.params, ("%O'Brien 10!%!_!!%",))
        for area in ("%", "_", "'"):
            with self.subTest(area=area):
                self.assertEqual(run_demo("details", area, 10)[1].rows, ())

    def test_report_limits_and_relation_names_are_validated(self):
        for limit in (0, 501, True, 1.5):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                build_report("details", "", limit)
        with self.assertRaises(ValueError):
            build_report("other", "", 10)
        with self.assertRaises(ValueError):
            build_report("details", "", 10, "DB.SCHEMA.INVALID VIEW")


class SnowflakeTest(unittest.TestCase):
    def setUp(self):
        self.env = {
            SNOWFLAKE_CONNECTION: "example",
            "SQL_EXPLORER_SNOWFLAKE_ROLE": "EXPLORER_READ",
            "SQL_EXPLORER_SNOWFLAKE_WAREHOUSE": "EXPLORER_COMPUTE",
            "SQL_EXPLORER_SNOWFLAKE_VIEW": "DEMO_DB.FACILITIES.TASKS_READ",
        }
        self.cursor = Mock()
        self.connection = Mock()
        self.connection.cursor.return_value = self.cursor
        self.connect = Mock(return_value=self.connection)
        self.connector_error = type("ConnectorError", (Exception,), {})
        connector = SimpleNamespace(connect=self.connect, Error=self.connector_error)
        module = SimpleNamespace(connector=connector)
        patcher = patch.dict(sys.modules, {"snowflake": module})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_snowflake_uses_bounded_select_role_and_bound_filter(self):
        self.cursor.fetchmany.return_value = [(101, "Workshop", "Open", 25, "2025-05-01")]
        with patch.dict(os.environ, self.env, clear=True):
            report, result = run_snowflake("details", "Workshop", 1)

        settings = self.connect.call_args.kwargs
        self.assertEqual(settings["connection_name"], "example")
        self.assertEqual(settings["role"], "EXPLORER_READ")
        self.assertEqual(settings["paramstyle"], "qmark")
        self.assertEqual(settings["session_parameters"]["STATEMENT_TIMEOUT_IN_SECONDS"], 20)
        self.assertEqual(len(self.cursor.execute.call_args_list), 2)
        self.assertEqual(self.cursor.execute.call_args_list[0].args, ("USE SECONDARY ROLES NONE",))
        self.assertEqual(self.cursor.execute.call_args_list[1].args, (report.sql, ("%Workshop%",)))
        self.assertIn("FROM DEMO_DB.FACILITIES.TASKS_READ", report.sql)
        self.cursor.fetchmany.assert_called_once_with(2)
        self.assertEqual(len(result.rows), 1)
        self.cursor.close.assert_called_once()
        self.connection.close.assert_called_once()

    def test_missing_or_incomplete_relation_fails_before_connect(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ExplorerError, SNOWFLAKE_CONNECTION):
                run_snowflake("details", "", 10)
        incomplete = {**self.env, "SQL_EXPLORER_SNOWFLAKE_VIEW": "ONE_PART"}
        with patch.dict(os.environ, incomplete, clear=True):
            with self.assertRaisesRegex(ExplorerError, r"DATABASE\.SCHEMA\.VIEW"):
                run_snowflake("details", "", 10)
        self.connect.assert_not_called()

    def test_connector_errors_are_sanitized_and_resources_close(self):
        self.cursor.fetchmany.side_effect = self.connector_error("driver details")
        with patch.dict(os.environ, self.env, clear=True):
            with self.assertRaises(ExplorerError) as failure:
                run_snowflake("details", "", 10)
        self.assertNotIn("driver details", str(failure.exception))
        self.cursor.close.assert_called_once()
        self.connection.close.assert_called_once()
