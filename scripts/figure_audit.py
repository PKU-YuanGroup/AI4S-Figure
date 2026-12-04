"""数据图任务自动审计。

根据任务工作区中的 manifest、角色映射和最近一次运行记录，重新执行输入
契约校验，并检查输出图片是否存在、可读、为 RGB 且像素尺寸符合运行记录。
审计结果写入 .yuankong/audit.json。
"""

from __future__ import annotations

import argparse
from datetime import datetime
import importlib.util
from pathlib import Path
import sys

import matplotlib.image as mpimg

from chart_selector import get_contract, read_table, validate_input
from journal_formats import get_format
from mapping import load_mapping, validate_mapping
from task_meta import load_manifest, write_audit

SCHEMA_VERSION = "1.0"


def _resolve_workspace_path(workspace: Path, value: str | Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else workspace / path


def _load_dataframe(workspace: Path, manifest: dict, working_script: Path,
                    run: dict) -> object:
    input_path = run.get("input")
    if input_path:
        resolved = _resolve_workspace_path(workspace, input_path)
        return read_table(resolved)

    if not working_script.is_file():
        raise FileNotFoundError(f"工作脚本不存在: {working_script}")

    module_name = f"audit_{manifest['template_id']}"
    spec = importlib.util.spec_from_file_location(module_name, working_script)
    if spec is None or spec.loader is None:
        raise ImportError(f"无法加载工作脚本: {working_script}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not hasattr(module, "BUILTIN_DF"):
        raise AttributeError(f"工作脚本缺少 BUILTIN_DF: {working_script}")
    return module.BUILTIN_DF


def _check_output(run: dict, output: Path, journal_format) -> tuple[
    list[str], list[str], dict[str, str], dict[str, int | str]
]:
    errors: list[str] = []
    warnings: list[str] = []
    checks: dict[str, str] = {}
    output_info: dict[str, int | str] = {"path": str(output)}

    expected_suffix = f".{journal_format.raster_format}"
    if output.suffix.lower() != expected_suffix:
        errors.append(
            f"输出后缀应为 {expected_suffix}，实际 {output.suffix.lower()!r}"
        )
        checks["export_contract"] = "failed"
    else:
        checks["export_contract"] = "passed"

    if not output.is_file():
        errors.append(f"输出文件不存在: {output}")
        checks["output_exists"] = "failed"
        return errors, warnings, checks, output_info
    checks["output_exists"] = "passed"

    size_bytes = output.stat().st_size
    output_info["bytes"] = size_bytes
    if size_bytes <= 0:
        errors.append("输出文件为空")
        checks["output_nonempty"] = "failed"
        return errors, warnings, checks, output_info
    checks["output_nonempty"] = "passed"

    try:
        image = mpimg.imread(output)
    except Exception as exc:  # Matplotlib raises backend-specific exceptions.
        errors.append(f"输出图片无法读取: {exc}")
        checks["output_readable"] = "failed"
        return errors, warnings, checks, output_info
    checks["output_readable"] = "passed"

    if image.ndim != 3 or image.shape[2] != 3:
        errors.append(
            f"输出图片应为 RGB 三通道，实际 ndim={image.ndim}, "
            f"channels={image.shape[2] if image.ndim == 3 else 1}"
        )
        checks["color_mode"] = "failed"
    else:
        checks["color_mode"] = "passed"

    height_px, width_px = image.shape[0], image.shape[1]
    output_info["width_px"] = width_px
    output_info["height_px"] = height_px

    figsize = run.get("figsize")
    dpi = run.get("dpi")
    if not isinstance(figsize, list) or len(figsize) != 2 or not isinstance(dpi, int):
        warnings.append("运行记录缺少有效的 figsize 或 dpi，无法审计像素尺寸")
        checks["pixel_dimensions"] = "skipped"
        return errors, warnings, checks, output_info

    expected_width = round(float(figsize[0]) * dpi)
    expected_height = round(float(figsize[1]) * dpi)
    output_info["expected_width_px"] = expected_width
    output_info["expected_height_px"] = expected_height
    if (width_px, height_px) != (expected_width, expected_height):
        errors.append(
            "像素尺寸不匹配: "
            f"expected=({expected_width}, {expected_height}), "
            f"actual=({width_px}, {height_px})"
        )
        checks["pixel_dimensions"] = "failed"
    else:
        checks["pixel_dimensions"] = "passed"

    return errors, warnings, checks, output_info


def audit_workspace(workspace: Path, strict: bool = False) -> dict:
    """执行完整审计并返回 audit 字典。"""

    manifest = load_manifest(workspace)
    template_id = str(manifest["template_id"])
    contract = get_contract(template_id)
    role_map_path = workspace / str(manifest.get("role_map", "role_map.json"))
    role_mapping = load_mapping(role_map_path)

    runs = manifest.get("runs", [])
    if not isinstance(runs, list) or not runs:
        raise ValueError("manifest 中没有运行记录，无法审计")
    run = runs[-1]
    if not isinstance(run, dict):
        raise ValueError("最近一次运行记录格式无效")

    working_script = workspace / str(manifest.get("working_script",
                                                 f"{template_id}.py"))
    df = _load_dataframe(workspace, manifest, working_script, run)

    errors: list[str] = []
    warnings: list[str] = []
    checks: dict[str, str] = {
        "manifest": "passed",
        "working_script": "passed" if working_script.is_file() else "failed",
        "role_map": "passed",
    }

    mapping_errors, mapping_warnings = validate_mapping(df, contract, role_mapping)
    errors.extend(mapping_errors)
    warnings.extend(mapping_warnings)
    checks["mapping"] = "failed" if mapping_errors else "passed"

    validation = validate_input(
        df, contract, set(role_mapping.categorical_names)
    )
    checks["contract"] = "failed" if validation.errors else "passed"
    errors.extend(validation.errors)
    warnings.extend(validation.warnings)
    warnings.extend(run.get("warnings", []))

    output = _resolve_workspace_path(workspace, run["output"])
    journal_format = get_format("default")
    output_errors, output_warnings, output_checks, output_info = _check_output(
        run, output, journal_format
    )
    errors.extend(output_errors)
    warnings.extend(output_warnings)
    checks.update(output_checks)

    if errors:
        status = "failed"
    elif warnings:
        status = "passed_with_warnings"
    else:
        status = "passed"
    if strict and warnings:
        status = "failed"

    return {
        "schema_version": SCHEMA_VERSION,
        "audited_at": datetime.now().astimezone().isoformat(),
        "workspace": str(workspace),
        "template_id": template_id,
        "status": status,
        "errors": errors,
        "warnings": warnings,
        "checks": checks,
        "output": output_info,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True, help="任务工作区路径")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="存在 warning 时也标记为 failed",
    )
    args = parser.parse_args()
    workspace = Path(args.workspace)

    try:
        audit = audit_workspace(workspace, strict=args.strict)
    except (FileNotFoundError, ValueError, KeyError, ImportError, AttributeError) as exc:
        print(f"error: {exc}")
        raise SystemExit(1)

    write_audit(workspace, audit)
    print(f"status: {audit['status']}")
    print(f"errors: {len(audit['errors'])}")
    print(f"warnings: {len(audit['warnings'])}")
    if audit["status"] == "failed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
