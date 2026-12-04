"""自动审计模块测试。"""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

import figure_audit
from task_meta import load_manifest, write_audit


class TestFigureAudit(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.workspace = Path(self.temp_dir.name)
        self._prepare_workspace()

    def tearDown(self):
        self.temp_dir.cleanup()

    def _prepare_workspace(self):
        init_script = SKILL / "scripts" / "init_task.py"
        subprocess.run(
            [
                sys.executable,
                str(init_script),
                "--id",
                "grouped_bar",
                "--workspace",
                str(self.workspace),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        role_path = self.workspace / "role_map.json"
        with role_path.open("w", encoding="utf-8") as handle:
            json.dump({
                "schema_version": "1.0",
                "roles": {
                    "x": "Type",
                    "group": "Sample number",
                    "y": "Absolute number of indicated cells",
                },
                "categorical_names": ["Type", "Sample number"],
                "units": {},
                "category_order": {},
                "labels": {},
                "palette": "pastel_06",
                "language": "zh",
                "title": None,
            }, handle, ensure_ascii=False)

    def _run_template(self):
        result = subprocess.run(
            [
                sys.executable,
                str(self.workspace / "grouped_bar.py"),
                "--mapping",
                str(self.workspace / "role_map.json"),
                "--output",
                str(self.workspace / "figures" / "result"),
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            self.fail(
                f"template failed\nstdout={result.stdout}\nstderr={result.stderr}"
            )

    def test_successful_audit(self):
        self._run_template()
        audit = figure_audit.audit_workspace(self.workspace)
        write_audit(self.workspace, audit)
        self.assertEqual(audit["status"], "passed")
        self.assertEqual(audit["errors"], [])
        self.assertEqual(audit["checks"]["pixel_dimensions"], "passed")

    def test_external_input_uses_relative_paths(self):
        external_dir = self.workspace.parent / "external"
        external_dir.mkdir()
        external = external_dir / "source.csv"
        pd.DataFrame({
            "Sample number": ["S1", "S2", "S1", "S2"],
            "Type": ["A", "A", "B", "B"],
            "Absolute number of indicated cells": [12, 18, 22, 17],
        }).to_csv(external, index=False)

        result = subprocess.run(
            [
                sys.executable,
                str(self.workspace / "grouped_bar.py"),
                "--input",
                str(external),
                "--mapping",
                str(self.workspace / "role_map.json"),
                "--language",
                "en",
                "--output",
                str(self.workspace / "figures" / "external"),
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            self.fail(
                f"template failed\nstdout={result.stdout}\nstderr={result.stderr}"
            )

        manifest = load_manifest(self.workspace)
        run = manifest["runs"][-1]
        self.assertEqual(run["input"], "data/source.csv")
        self.assertEqual(run["output"], "figures/external.jpg")
        self.assertEqual(run["language"], "en")
        self.assertTrue((self.workspace / "data" / "source.csv").is_file())

        audit = figure_audit.audit_workspace(self.workspace)
        self.assertEqual(audit["status"], "passed")

    def test_missing_output_fails(self):
        self._run_template()
        output = self.workspace / "figures" / "result.jpg"
        output.unlink()
        audit = figure_audit.audit_workspace(self.workspace)
        self.assertEqual(audit["status"], "failed")
        self.assertTrue(
            any("输出文件不存在" in item for item in audit["errors"])
        )


if __name__ == "__main__":
    unittest.main()
