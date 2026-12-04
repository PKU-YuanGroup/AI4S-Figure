"""模板批量冒烟测试：逐个运行 templates/ 下的单脚本案例。

每个模板都是自包含脚本，内置数据、可独立运行。本测试用子进程在无头(Agg)
环境下运行每个模板，导出到临时目录，校验：
- 进程退出码为 0（契约门通过、无异常）；
- 至少产出一个非空导出文件。

运行：python tests/run_smoke.py
只验证"能跑通并出图"，不断言视觉/统计正确性。
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
TEMPLATES = SKILL / "templates"


def run_one(script: Path, outdir: Path) -> tuple[bool, str]:
    stem = outdir / script.stem
    proc = subprocess.run(
        [sys.executable, str(script), "--output", str(stem)],
        capture_output=True, text=True, timeout=180,
    )
    if proc.returncode != 0:
        return False, f"{script.name}: exit={proc.returncode}\n{proc.stderr[-800:]}"
    produced = list(outdir.glob(script.stem + ".*"))
    nonempty = [p for p in produced if p.stat().st_size > 0]
    if not nonempty:
        return False, f"{script.name}: 无导出文件\n{proc.stdout[-400:]}{proc.stderr[-400:]}"
    return True, f"{script.name}: OK -> {nonempty[0].name}"


def main() -> int:
    scripts = sorted(TEMPLATES.glob("*.py"))
    if not scripts:
        print("templates/ 下没有可运行的 .py 案例")
        return 1
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        outdir = Path(tmp)
        for script in scripts:
            try:
                ok, msg = run_one(script, outdir)
            except subprocess.TimeoutExpired:
                ok, msg = False, f"{script.name}: 超时(>180s)"
            print(("[PASS] " if ok else "[FAIL] ") + msg)
            if not ok:
                failures.append(script.name)
    print(f"\n共 {len(scripts)} 个模板，失败 {len(failures)} 个")
    if failures:
        print("失败:", ", ".join(failures))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
