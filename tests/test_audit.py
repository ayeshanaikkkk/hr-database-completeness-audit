"""
Tests for the HR audit.  Run from the repository's main folder:
    python tests/test_audit.py
Uses only the Python standard library (unittest).
"""
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from audit import run_audit  # noqa: E402
from checks import CHECKS  # noqa: E402

DATA = os.path.join(ROOT, "data")


def audit(label):
    log = os.path.join(tempfile.mkdtemp(), "log.db")
    _, overall, results = run_audit(os.path.join(DATA, f"snapshot_{label}.db"), label, log)
    return overall, {r["id"]: r for r in results}


class TestAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.clean_score, cls.clean = audit("CLEAN")
        cls.a_score, cls.a = audit("A")
        with open(os.path.join(DATA, "injected_A.json")) as f:
            cls.injected = json.load(f)

    def test_catalogue_has_50_unique_checks(self):
        ids = [c["id"] for c in CHECKS]
        self.assertEqual(len(ids), 50)
        self.assertEqual(len(set(ids)), 50)

    def test_every_check_runs_without_sql_error(self):
        for snap in (self.clean, self.a):
            for cid, r in snap.items():
                self.assertIsNone(r.get("error"), cid)
                self.assertIsNotNone(r["fails"], cid)

    def test_clean_snapshot_scores_100_with_zero_violations(self):
        self.assertEqual(self.clean_score, 100.0)
        bad = [cid for cid, r in self.clean.items() if r["fails"]]
        self.assertEqual(bad, [], f"false alarms on clean data: {bad}")

    def test_defective_snapshot_is_flagged(self):
        self.assertLess(self.a_score, 100.0)
        self.assertTrue(all(r["fails"] > 0 for r in self.a.values()))

    def test_simple_checks_match_injected_counts(self):
        """Checks that depend on one isolated injection must equal the injected count."""
        pairs = {"C01": "email_null", "C02": "phone_null", "C03": "dob_null", "C04": "pan_null",
                 "C05": "join_null", "C06": "dept_null", "C07": "mgr_null", "R01": "orphan_dept",
                 "R02": "orphan_mgr", "R03": "orphan_pos", "R04": "orphan_sal", "R05": "orphan_att",
                 "R06": "orphan_leave", "K07": "bad_salary", "K09": "leave_end_before_start",
                 "K10": "leave_days_mismatch", "K11": "checkout_before_in", "K14": "bad_email",
                 "K15": "bad_status", "B02": "multi_cur_pos", "B04": "multi_cur_sal"}
        for cid, key in pairs.items():
            self.assertEqual(self.a[cid]["fails"], self.injected[key], f"{cid} vs {key}")

    def test_scores_are_between_0_and_100(self):
        for r in self.a.values():
            self.assertTrue(0 <= r["score"] <= 100, r["id"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
