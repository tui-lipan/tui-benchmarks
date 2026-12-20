import csv
import gzip
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import study


class AuditTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        shutil.copytree(study.REFERENCE / "ryzen", self.directory, dirs_exist_ok=True)
        self.data = self.directory / "termbox2.csv"
        with self.data.open(newline="") as stream:
            self.head, *self.rows = csv.reader(stream)

    def rejected(self, reason):
        with self.data.open("w", newline="") as stream:
            csv.writer(stream).writerows([self.head, *self.rows])
        with self.assertRaisesRegex(ValueError, reason):
            study.read_pairs(self.directory, 12)

    def test_duplicate_replaces_another_workload(self):
        self.rows[-1] = self.rows[0]
        self.rejected("duplicate")

    def test_missing_workload(self):
        self.rows.pop()
        self.rejected("incomplete case matrix")

    def test_execution_order_drift(self):
        self.rows[0][2] = self.rows[-1][2]
        self.rejected("run order")

    def test_ratio_drift(self):
        self.rows[0][-1] = "1.0"
        self.rejected("ratio")

    @patch.dict(study.DIGESTS, clear=True)
    def test_output_must_match_grid_changes(self):
        for case, size in (("dense-200-60", 0), ("steady-200-60", 42)):
            with self.subTest(case=case):
                with gzip.open(self.directory / "samples.csv.gz", "wt", newline="") as stream:
                    writer = csv.writer(stream)
                    writer.writerow(["case", "block", "version", "sample", "ns", "bytes"])
                    for engine in ("candidate", "termbox2"):
                        for i in range(study.CASES[case]):
                            writer.writerow([case, 0, engine, i, 100, size])
                with self.assertRaisesRegex(ValueError, "unexpected empty or nonempty output"):
                    study.check_samples(self.directory, {(case, 0): (100, 100)})

    def test_paired_ratio_differs_from_ratio_of_medians(self):
        results = [(1000, 4000), (2000, 1000), (3000, 3000)]
        pairs = {(case, i): pair for case in study.CASES for i, pair in enumerate(results)}
        self.assertIn("| dense-200-60 | 2.00 | 3.00 | 1.00× | 0.50–4.00× |",
                      study.table(pairs, 3))
