"""核心模块单元测试：色卡、契约校验、期刊导出契约。

运行：python -m pytest tests/test_core.py  或  python tests/test_core.py
只测逻辑与元数据，不做视觉断言。
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

import pandas as pd  # noqa: E402

from chart_selector import get_contract, validate_input  # noqa: E402
from color_palette import Palette, get_colors, register_palette  # noqa: E402
from journal_formats import export_figure, get_figsize, get_format  # noqa: E402


class TestPalette(unittest.TestCase):
    def test_register_and_get(self):
        register_palette(Palette("unit-demo", ("#111111", "#222222"), "demo", False))
        self.assertEqual(get_colors("unit-demo", n=2), ["#111111", "#222222"])

    def test_overflow_raises(self):
        register_palette(Palette("unit-small", ("#111111",), "demo", False))
        with self.assertRaises(ValueError):
            get_colors("unit-small", n=3)  # 不静默截断/循环

    def test_unregistered_raises(self):
        with self.assertRaises(KeyError):
            get_colors("no-such-palette-xyz")


class TestContract(unittest.TestCase):
    def test_bar_chart_ok(self):
        df = pd.DataFrame({"Type": ["A", "B", "C"], "Value": [1.0, 2.0, 3.0]})
        res = validate_input(df, get_contract("bar_chart"))
        self.assertTrue(res.ok, res.errors)

    def test_structure_mismatch_fails(self):
        # grouped_bar 需要 2 分类 + 1 数值；给 1 分类应报错
        df = pd.DataFrame({"Type": ["A", "B"], "Value": [1.0, 2.0]})
        res = validate_input(df, get_contract("grouped_bar"))
        self.assertFalse(res.ok)

    def test_duplicate_combination_fails(self):
        df = pd.DataFrame({
            "Type": ["A", "A"], "Sample": ["1", "1"], "Value": [1.0, 2.0]
        })
        res = validate_input(df, get_contract("grouped_bar"))
        self.assertFalse(res.ok)  # 组合重复须硬报错


class TestExportContract(unittest.TestCase):
    def test_default_is_jpg_300_rgb(self):
        fmt = get_format("default")
        self.assertEqual(fmt.raster_format, "jpg")
        self.assertEqual(fmt.dpi, 300)
        self.assertEqual(fmt.color_space, "RGB")

    def test_figsize_double(self):
        w, h = get_figsize("default", "double")
        self.assertAlmostEqual(w, 180.0 / 25.4, places=3)

    def test_export_writes_readable_jpg(self):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(3, 2))
        ax.plot([0, 1], [0, 1])
        stem = Path(tempfile.gettempdir()) / "yuankong_unit_export"
        paths = export_figure(fig, "default", str(stem))
        out = Path(paths[0])
        self.assertTrue(out.exists() and out.stat().st_size > 0)
        self.assertEqual(out.suffix, ".jpg")
        plt.close(fig)


if __name__ == "__main__":
    unittest.main()
