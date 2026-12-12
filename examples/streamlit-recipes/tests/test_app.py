import os
from pathlib import Path
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from reports import SNOWFLAKE_CONNECTION


APP_FILE = Path(__file__).resolve().parents[1] / "app.py"


class AppTestCase(unittest.TestCase):
    def setUp(self):
        patcher = patch.dict(os.environ, {SNOWFLAKE_CONNECTION: ""})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_offline_demo_flow(self):
        app = AppTest.from_file(APP_FILE, default_timeout=10).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.sidebar.selectbox[0].options, ["SQLite demo"])
        self.assertEqual(len(app.dataframe), 0)

        app.selectbox(key="report").select("summary")
        app.text_input(key="area").input("workshop")
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.dataframe[0].value.to_dict("records"), [
            {"area": "Workshop", "task_count": 3, "total_minutes": 120}
        ])
        self.assertEqual(len(app.get("download_button")), 1)

        app.text_input(key="area").input("missing")
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.dataframe), 0)
        self.assertEqual(app.info[0].value, "No rows match the selected filters.")
        self.assertEqual(len(app.get("download_button")), 1)

    def test_switching_sources_clears_the_previous_download(self):
        with patch.dict(os.environ, {SNOWFLAKE_CONNECTION: "example"}):
            app = AppTest.from_file(APP_FILE, default_timeout=10).run()
            app.number_input(key="limit").set_value(2)
            app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.dataframe[0].value), 2)
            self.assertIn("first 2 rows", app.info[0].value)
            self.assertEqual(len(app.get("download_button")), 1)
            # Switching the source without submitting must never run a remote query.
            with patch("reports.run_snowflake") as remote:
                app.sidebar.selectbox[0].select("Snowflake").run()
                remote.assert_not_called()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.dataframe), 0)
            self.assertEqual(len(app.get("download_button")), 0)
