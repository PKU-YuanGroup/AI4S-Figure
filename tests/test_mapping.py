"""角色映射模块测试。"""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

import pandas as pd

import pastel_palette  # noqa: F401
from chart_selector import get_contract
from color_palette import Palette, register_palette
from mapping import RoleMapping, label_for, load_mapping, validate_mapping


class TestRoleMapping(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp = Path(self.temp_dir.name)
        self.df = pd.DataFrame({
            "Type": ["A", "A", "B", "B"],
            "Sample": ["S1", "S2", "S1", "S2"],
            "Value": [1.0, 2.0, 3.0, 4.0],
        })
        self.contract = get_contract("grouped_bar")
        self.mapping = RoleMapping(
            schema_version="1.0",
            roles={"x": "Type", "group": "Sample", "y": "Value"},
            categorical_names=("Type", "Sample"),
            units={},
            category_order={},
            labels={"x": "类别"},
            palette="pastel_06",
            language="zh",
            title=None,
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_valid_mapping(self):
        errors, warnings = validate_mapping(
            self.df, self.contract, self.mapping
        )
        self.assertEqual(errors, ())
        self.assertEqual(warnings, ())

    def test_load_mapping(self):
        path = self.temp / "role_map.json"
        with path.open("w", encoding="utf-8") as handle:
            json.dump({
                "schema_version": "1.0",
                "roles": {
                    "x": "Type",
                    "group": "Sample",
                    "y": "Value",
                },
                "categorical_names": ["Type", "Sample"],
                "units": {},
                "category_order": {},
                "labels": {},
                "palette": "pastel_06",
                "language": "zh",
                "title": None,
            }, handle, ensure_ascii=False)
        loaded = load_mapping(path)
        self.assertEqual(loaded.roles["y"], "Value")

    def test_missing_column_fails(self):
        bad = RoleMapping(
            schema_version="1.0",
            roles={"x": "Missing", "group": "Sample", "y": "Value"},
            categorical_names=("Sample",),
            units={},
            category_order={},
            labels={},
            palette="pastel_06",
            language="zh",
            title=None,
        )
        errors, _ = validate_mapping(self.df, self.contract, bad)
        self.assertTrue(any("Missing" in item for item in errors))

    def test_unknown_role_fails(self):
        bad = RoleMapping(
            schema_version="1.0",
            roles={
                "x": "Type",
                "group": "Sample",
                "y": "Value",
                "facet": "Type",
            },
            categorical_names=("Type", "Sample"),
            units={},
            category_order={},
            labels={},
            palette="pastel_06",
            language="zh",
            title=None,
        )
        errors, _ = validate_mapping(self.df, self.contract, bad)
        self.assertTrue(any("未知角色" in item for item in errors))

    def test_wide_mapping(self):
        df = pd.DataFrame({
            "G1": [1.0, 2.0],
            "G2": [1.0, 2.0],
            "G3": [1.0, 2.0],
            "G4": [1.0, 2.0],
            "G5": [1.0, 2.0],
            "G6": [1.0, 2.0],
        })
        register_palette(Palette(
            "test-wide-six",
            ("#111111", "#222222", "#333333", "#444444", "#555555", "#666666"),
            "wide test palette",
            False,
        ))
        mapping = RoleMapping(
            schema_version="1.0",
            roles={"values": ("G1", "G2", "G3", "G4", "G5", "G6")},
            categorical_names=(),
            units={},
            category_order={},
            labels={},
            palette="test-wide-six",
            language="zh",
            title=None,
        )
        errors, _ = validate_mapping(
            df, get_contract("box_scatter"), mapping
        )
        self.assertEqual(errors, ())

    def test_label_helper(self):
        self.assertEqual(label_for(self.mapping, "x", "fallback"), "类别")
        self.assertEqual(label_for(self.mapping, "y", "fallback"), "fallback")


if __name__ == "__main__":
    unittest.main()
