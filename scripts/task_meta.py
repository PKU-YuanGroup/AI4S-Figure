"""任务工作区元数据读写。

管理 .yuankong 目录下的 manifest、运行记录和审计结果。调用方负责
保证传入的工作区路径来自当前任务，本模块不猜测任务目录。
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

META_DIRNAME = ".yuankong"
MANIFEST_NAME = "manifest.json"
AUDIT_NAME = "audit.json"


def meta_dir(workspace: str | Path) -> Path:
    """返回工作区的元数据目录路径。"""

    return Path(workspace) / META_DIRNAME


def ensure_meta_dir(workspace: str | Path) -> Path:
    """确保元数据目录存在并返回其路径。"""

    path = meta_dir(workspace)
    path.mkdir(parents=True, exist_ok=True)
    return path


def manifest_path(workspace: str | Path) -> Path:
    """返回 manifest 文件路径。"""

    return meta_dir(workspace) / MANIFEST_NAME


def audit_path(workspace: str | Path) -> Path:
    """返回 audit 文件路径。"""

    return meta_dir(workspace) / AUDIT_NAME


def load_manifest(workspace: str | Path) -> dict[str, Any]:
    """读取 manifest；内容不是对象时抛出 ValueError。"""

    path = manifest_path(workspace)
    if not path.is_file():
        raise FileNotFoundError(f"manifest 不存在: {path}")
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("manifest 必须是 JSON 对象")
    return data


def write_manifest(workspace: str | Path, manifest: dict[str, Any]) -> Path:
    """写入 manifest，并返回文件路径。"""

    if not isinstance(manifest, dict):
        raise ValueError("manifest 必须是字典")
    path = ensure_meta_dir(workspace) / MANIFEST_NAME
    with path.open("w", encoding="utf-8") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)
    return path


def append_run(workspace: str | Path, run_record: dict[str, Any]) -> dict[str, Any]:
    """追加一次运行记录并返回更新后的 manifest。"""

    if not isinstance(run_record, dict):
        raise ValueError("运行记录必须是字典")
    manifest = load_manifest(workspace)
    runs = manifest.get("runs", [])
    if not isinstance(runs, list):
        raise ValueError("manifest.runs 必须是列表")
    runs.append(run_record)
    manifest["runs"] = runs
    write_manifest(workspace, manifest)
    return manifest


def write_audit(workspace: str | Path, audit: dict[str, Any]) -> Path:
    """写入审计结果，并返回文件路径。"""

    if not isinstance(audit, dict):
        raise ValueError("audit 必须是字典")
    path = ensure_meta_dir(workspace) / AUDIT_NAME
    with path.open("w", encoding="utf-8") as handle:
        json.dump(audit, handle, ensure_ascii=False, indent=2)
    return path


def load_audit(workspace: str | Path) -> dict[str, Any]:
    """读取审计结果。"""

    path = audit_path(workspace)
    if not path.is_file():
        raise FileNotFoundError(f"audit 不存在: {path}")
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("audit 必须是 JSON 对象")
    return data
