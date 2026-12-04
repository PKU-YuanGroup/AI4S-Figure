"""任务工作区与初始化模块测试。"""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

import init_task
from task_meta import (
    append_run,
    load_audit,
    load_manifest,
    write_audit,
    write_manifest,
)


class TestWorkspace(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_initialize_workspace(self):
        workspace = self.temp / "task"
        result = init_task.initialize(
            "grouped_bar", workspace, force=False
        )
        self.assertEqual(result["working_script"], "created")
        self.assertTrue((workspace / "grouped_bar.py").is_file())
        self.assertTrue((workspace / "role_map.json").is_file())
        manifest = load_manifest(workspace)
        self.assertEqual(manifest["template_id"], "grouped_bar")
        self.assertEqual(manifest["color_role"], "group")
        self.assertEqual(manifest["skill_root"], str(SKILL))
        self.assertTrue((workspace / "data").is_dir())
        self.assertTrue((workspace / "figures").is_dir())

    def test_duplicate_requires_force(self):
        workspace = self.temp / "task"
        init_task.initialize("grouped_bar", workspace, force=False)
        with self.assertRaises(FileExistsError):
            init_task.initialize("grouped_bar", workspace, force=False)
        result = init_task.initialize(
            "grouped_bar", workspace, force=True
        )
        self.assertEqual(result["working_script"], "skipped")

    def test_unregistered_template_fails(self):
        with self.assertRaises(ValueError):
            init_task.initialize(
                "missing_template", self.temp / "bad", force=False
            )

    def test_manifest_and_audit_io(self):
        workspace = self.temp / "meta"
        write_manifest(workspace, {
            "schema_version": "1.0",
            "template_id": "grouped_bar",
            "runs": [],
        })
        manifest = append_run(workspace, {"rows": 3})
        self.assertEqual(manifest["runs"][0]["rows"], 3)
        write_audit(workspace, {"status": "passed"})
        self.assertEqual(load_audit(workspace)["status"], "passed")


if __name__ == "__main__":
    unittest.main()
