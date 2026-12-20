"""Regression cases for incomplete, incompatible and corrupted observations."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

from emulator import compare as vt
from framework import compare as apps
from framework import hosted


class EmulatorTests(unittest.TestCase):
    def mutate(self, name, key, value):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name)
        rows = list(vt.records(vt.ROOT / "reference/epyc" / name))
        rows[0][key] = value
        with (path / name).open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0], delimiter="\t")
            writer.writeheader()
            writer.writerows(rows)
        return path

    def test_inconsistent_rate(self):
        path = self.mutate("fixed-raw.tsv", "mib_s", "2.0")
        with self.assertRaisesRegex(ValueError, "inconsistent rate"):
            list(vt.ingestion(path, "fixed"))

    def test_wrong_variable_read_result(self):
        path = self.mutate("variable-raw.tsv", "vp_digest", "0000000000000000")
        with self.assertRaisesRegex(ValueError, "state drift"):
            list(vt.ingestion(path, "variable"))

    def test_wrong_history_tail(self):
        path = self.mutate("history-raw.tsv", "tail_digest", "1111111111111111")
        with self.assertRaisesRegex(ValueError, "wrong input or tail"):
            list(vt.history(path, 5, False))


class FrameworkTests(unittest.TestCase):
    def setUp(self):
        with (apps.ROOT / "reference/applications.csv").open(newline="") as source:
            self.samples = list(csv.DictReader(source))

    def test_wrong_process_order_in_one_mode(self):
        a, b = self.samples[1], self.samples[3]
        a["position"], b["position"] = b["position"], a["position"]
        with self.assertRaisesRegex(ValueError, "incorrect rotation"):
            apps.audit(self.samples)

    def test_dropped_paced_keys(self):
        self.samples[1]["keys"] = "31"
        with self.assertRaisesRegex(ValueError, "unexpected schedule"):
            apps.audit(self.samples)


class HostedTests(unittest.TestCase):
    def setUp(self):
        with (hosted.HERE / "hosted/results/rows.tsv").open(newline="") as stream:
            self.samples = list(csv.DictReader(stream, delimiter="\t"))

    def test_incomplete_process_pair(self):
        with self.assertRaisesRegex(ValueError, "trial matrix"):
            hosted.summarize(self.samples[1:])

    def test_repeated_batch_with_one_missing(self):
        self.samples[-1] = self.samples[0]
        with self.assertRaisesRegex(ValueError, "duplicate row"):
            hosted.summarize(self.samples)

    def test_follow_up_requires_its_own_batches(self):
        with self.assertRaisesRegex(ValueError, "trial matrix"):
            hosted.summarize(self.samples, hosted.FOLLOW_UP)
        for row in self.samples:
            if row["build"] == "candidate":
                row["build"] = "follow-up"
        with self.assertRaisesRegex(ValueError, "trial matrix"):
            hosted.summarize(self.samples)
        report = hosted.summarize(self.samples, hosted.FOLLOW_UP)
        self.assertIn("ASCII follow-up", report)
        self.assertIn(f"| afb1f8fc | {hosted.FOLLOW_UP['follow-up'][:8]} |", report)

    def test_audit_rejects_mismatched_host(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            metadata = {"commits": hosted.FOLLOW_UP, "driver_sha256": hosted.DRIVER}
            (path / "host.json").write_text(json.dumps(metadata))
            with self.assertRaisesRegex(ValueError, "do not match host"):
                hosted.audit(path / "rows.tsv", hosted.PINS)

    def test_generated_report_matches_raw_batches(self):
        recorded = (hosted.HERE / "hosted/results/REPORT.md").read_text()
        self.assertEqual(hosted.summarize(self.samples), recorded)
