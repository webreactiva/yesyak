#!/usr/bin/env python3
"""Tests of the gate tally in check_yesyak.py. Run: python3 tests/test_check_yesyak_tally.py"""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills" / "ask-yak" / "scripts" / "check_yesyak.py"


def entry(**counts):
    return {"approved": 0, "changed": 0, "missed": 0, "do_not_ask": 0, "streak": 0, "last": "2026-12-07", **counts}


class GateTally(unittest.TestCase):
    def check(self, tally, *options):
        with tempfile.TemporaryDirectory() as root:
            Path(root, "AGENTS.md").write_text("# Project\n")
            if tally is not None:
                Path(root, ".scratchpad").mkdir()
                Path(root, ".scratchpad", "gate-tally.json").write_text(tally if isinstance(tally, str) else json.dumps(tally))
            env = {**os.environ, "HOME": root}
            result = subprocess.run(["python3", str(SCRIPT), *(options or ("--tally",))], cwd=root, env=env, capture_output=True, text=True)
            return result.returncode, "".join(l for l in result.stdout.splitlines(True) if not l.startswith("setup: "))

    def test_a_project_without_setup_says_so(self):
        with tempfile.TemporaryDirectory() as root:
            Path(root, "AGENTS.md").write_text("# Project\n")
            out = subprocess.run(["python3", str(SCRIPT)], cwd=root, env={**os.environ, "HOME": root}, capture_output=True, text=True).stdout
        self.assertIn("setup: AGENTS.md has no YesYak block", out)
        self.assertIn("setup: no pilot profile", out)

    def test_no_tally_prints_nothing(self):
        self.assertEqual(self.check(None), (0, ""))

    def test_streak_at_threshold_proposes_a_lighter_gate(self):
        code, out = self.check({"plan approval": entry(approved=5, streak=5)})
        self.assertEqual(code, 0)
        self.assertIn("tally: plan approval: 5 approvals in a row", out)

    def test_streak_under_threshold_or_reset_proposes_nothing(self):
        code, out = self.check({"plan approval": entry(approved=4, streak=4), "contract": entry(approved=9, changed=1, streak=0)})
        self.assertEqual((code, out), (0, ""))

    def test_without_the_option_the_tally_is_not_read(self):
        self.assertEqual(self.check({"plan approval": entry(approved=5, streak=5)}, "--dev"), (0, ""))

    def test_do_not_ask_proposes_removal(self):
        _, out = self.check({"always ask: open a browser": entry(do_not_ask=1)})
        self.assertIn("do not ask me this again", out)

    def test_broken_tally_is_a_note_not_a_failure(self):
        code, out = self.check("{not json")
        self.assertEqual(code, 0)
        self.assertIn("gate tally ignored", out)
        code, out = self.check({"contract": {"approved": -1}})
        self.assertEqual(code, 0)
        self.assertIn("gate tally entry ignored: 'contract'", out)


if __name__ == "__main__":
    unittest.main()
