import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import workroom as room


def cli(*args):
    return subprocess.run(
        [sys.executable, "-I", "-B", str(Path(room.__file__).resolve()), *args],
        capture_output=True, text=True, timeout=12,
    )


class ContextTests(unittest.TestCase):
    def test_complete_recent_turns_only(self):
        notes = ["old", "middle", "most recent"]
        expected = room.BRIEF + "\nmiddle\nmost recent"
        self.assertEqual(room.compact(notes, len(expected)), expected)
        self.assertEqual(room.compact(notes, len(expected) - 1),
                         room.BRIEF + "\nmost recent")
        self.assertEqual(room.compact(notes, len(room.BRIEF) + 4), room.BRIEF)
        self.assertEqual(notes, ["old", "middle", "most recent"])

    def test_brief_cannot_be_truncated(self):
        with self.assertRaises(ValueError):
            room.compact([], len(room.BRIEF) - 1)

    def test_prior_approval_is_not_current_approval(self):
        self.assertEqual(room.record(2, "1/check Hall approved. Roof and ten seats."),
                         "Hold for review.")

    def test_empty_history_yields_no_approval(self):
        result = room.run(room.Limits(context=len(room.BRIEF), rounds=1))
        self.assertEqual(result["events"][-1]["reply"], "Hold for review.")
        self.assertTrue(all(e["input_chars"] == len(room.BRIEF) for e in result["events"]))


class WorkroomTests(unittest.TestCase):
    def test_default_handoff_and_accounting(self):
        result = room.run()
        events = result["events"]
        self.assertEqual(result["stop"], "round_limit")
        self.assertEqual([e["role"] for e in events], ["plan", "check", "record"] * 2)
        self.assertEqual([e["reply"] for e in events[::3]], ["Pavilion", "Hall"])
        self.assertEqual(events[-1]["reply"], "Recommend the hall.")
        self.assertEqual(result["external_calls"], 0)
        self.assertEqual(result["service_fees_usd"], 0)
        for e in events:
            self.assertLessEqual(e["input_chars"], room.Limits.context)
            self.assertEqual(e["output_chars"], len(e["reply"]))
            self.assertEqual(e["credits"], e["input_chars"] + 3 * e["output_chars"])
        self.assertEqual(sum(e["credits"] for e in events), result["credits_used"])
        self.assertEqual(result["credits_used"], 963)
        self.assertEqual(result["credits_used"] + result["credits_left"], room.Limits.credits)

    def test_real_stall_is_bounded_and_following_roles_continue(self):
        # Independent outer deadline keeps a regression from hanging the test suite.
        proc = cli("--stuck", "check", "--seconds", "1", "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        result = json.loads(proc.stdout)
        events = result["events"]
        self.assertEqual(result["retired"], ["check"])
        self.assertEqual([e["status"] for e in events],
                         ["ok", "timeout", "ok", "ok", "ok"])
        self.assertEqual(events[1]["input_chars"], events[1]["credits"])
        self.assertEqual(events[1]["output_chars"], 0)
        self.assertEqual(events[1]["input_chars"], events[2]["input_chars"])
        self.assertEqual(events[-1]["round"], 2)
        self.assertEqual(events[-1]["reply"], "Hold for review.")

    def test_credits_checked_before_launch_even_at_boundary(self):
        ceiling = len(room.BRIEF) + 3 * room.REPLY_LIMIT
        with patch.object(room, "invoke", return_value=("ok", "A" * room.REPLY_LIMIT)) as call:
            short = room.run(room.Limits(credits=ceiling - 1))
            call.assert_not_called()
            self.assertEqual(short["stop"], "credit_limit")
            self.assertEqual(short["credits_used"], 0)
            full = room.run(room.Limits(credits=ceiling))
            call.assert_called_once()
            self.assertEqual(full["credits_left"], 0)
            self.assertEqual(full["stop"], "credit_limit")

    def test_small_budget_example(self):
        result = room.run(room.Limits(credits=400))
        self.assertEqual(result["stop"], "credit_limit")
        self.assertEqual(result["attempts"], 1)
        self.assertEqual(result["credits_left"], 338)

    def test_attempts_include_failed_turns(self):
        with patch.object(room, "invoke", return_value=("error", "")):
            result = room.run(room.Limits(attempts=1))
        self.assertEqual(result["stop"], "attempt_limit")
        self.assertEqual(result["attempts"], 1)
        self.assertEqual(result["credits_used"], len(room.BRIEF))

    def test_unavailable_workers_end_run_without_retry(self):
        with patch.object(subprocess, "run", side_effect=OSError("internal detail")):
            result = room.run()
        self.assertEqual(result["stop"], "no_agents")
        self.assertEqual(result["attempts"], 3)
        self.assertNotIn("internal detail", str(result))

    def test_reject_invalid_output(self):
        for body in (b" ", b"a\nb", b"x" * (room.REPLY_LIMIT + 1), b"\xff"):
            with self.subTest(body=body), patch.object(
                subprocess, "run", return_value=subprocess.CompletedProcess([], 0, body)
            ):
                status, reply = room.invoke("check", 1, room.BRIEF, 1, False)
                self.assertIn(status, ("error", "invalid"))
                self.assertEqual(reply, "")

    def test_bad_limits(self):
        for options in ({"seconds": float("nan")}, {"seconds": float("inf")},
                        {"seconds": 0}, {"seconds": 61}, {"credits": -1},
                        {"rounds": 101}, {"attempts": True}, {"context": 1}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                room.Limits(**options)
        with self.assertRaises(ValueError):
            room.run(stuck="unknown")
        self.assertEqual(cli("--seconds", "nan").returncode, 2)


if __name__ == "__main__":
    unittest.main()
