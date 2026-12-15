from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from story_to_bdd.cli import run_cli  # noqa: E402
from story_to_bdd.generator import generate_bdd_artifacts, load_story  # noqa: E402


class StoryToBddTests(unittest.TestCase):
    def test_generates_tagged_gherkin_and_scenario_outline(self) -> None:
        story = load_story(ROOT / "sample_data" / "cash_wire_story.json")
        artifacts = generate_bdd_artifacts(story)
        feature = artifacts["feature_text"]

        self.assertIn("Feature: Dual-Control Wire Payment Release", feature)
        for req_id in ("@REQ-01", "@REQ-02", "@REQ-03", "@REQ-04"):
            self.assertIn(req_id, feature)
        self.assertIn("Scenario Outline:", feature)
        self.assertIn("FEDWIRE", feature)

    def test_cli_writes_feature_and_traceability_matrix(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_cli(ROOT / "sample_data" / "cash_wire_story.json", out_dir=tmp_dir)
            out = Path(tmp_dir)
            self.assertTrue((out / "cib-104.feature").exists())
            rtm_md = (out / "traceability-matrix.md").read_text(encoding="utf-8")
            rtm_json = json.loads((out / "traceability-matrix.json").read_text(encoding="utf-8"))

            self.assertIn("4/4 (100.0%)", rtm_md)
            self.assertEqual(rtm_json["covered_count"], 4)
            self.assertEqual(rtm_json["total_requirements"], 4)


if __name__ == "__main__":
    unittest.main()
