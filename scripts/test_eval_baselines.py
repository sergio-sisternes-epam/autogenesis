from __future__ import annotations

import unittest
from pathlib import Path

from eval_baselines import SUBJECTS, manifest_bytes


ROOT = Path(__file__).resolve().parents[1]
SUBJECT_ROOT = ROOT / ".apm/evals/autogenesis/fixtures/subjects"


class EvalBaselineTests(unittest.TestCase):
    def test_committed_manifests_match_subject_fixtures(self) -> None:
        for subject in SUBJECTS:
            with self.subTest(subject=subject):
                source = SUBJECT_ROOT / subject
                manifest = SUBJECT_ROOT / f"{subject}.baseline.json"
                self.assertEqual(manifest.read_bytes(), manifest_bytes(source))


if __name__ == "__main__":
    unittest.main()
