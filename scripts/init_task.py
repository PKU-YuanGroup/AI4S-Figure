"""初始化数据图任务工作区。

从 templates/ 中复制一个模板工作副本，同时生成空白角色映射和初始
manifest。该命令不会覆盖已有任务文件，避免破坏用户适配结果。
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from chart_selector import BUILTIN_CONTRACTS
from task_meta import ensure_meta_dir, write_manifest

SCHEMA_VERSION = "1.0"
DATA_DIRNAME = "data"
FIGURES_DIRNAME = "figures"
ROLE_MAP_NAME = "role_map.json"


def skill_root() -> Path:
    """返回 yuankong-plot 根目录。"""

    return Path(__file__).resolve().parent.parent


def template_path(root: Path, template_id: str) -> Path:
    """返回原始模板路径。"""

    return root / "templates" / f"{template_id}.py"


def sha256_file(path: Path) -> str:
    """计算文件 SHA256。"""

    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def create_workspace(workspace: Path) -> None:
    """创建任务目录结构。"""

    workspace.mkdir(parents=True, exist_ok=True)
    (workspace / DATA_DIRNAME).mkdir(exist_ok=True)
    (workspace / FIGURES_DIRNAME).mkdir(exist_ok=True)
    ensure_meta_dir(workspace)


def starter_mapping() -> dict[str, Any]:
    """返回空白角色映射。"""

    return {
        "schema_version": SCHEMA_VERSION,
        "roles": {},
        "categorical_names": [],
        "units": {},
        "category_order": {},
        "labels": {},
        "palette": None,
        "language": "zh",
        "title": None,
    }


def build_manifest(root: Path, source: Path, template_id: str,
                   checksum: str, contract: Any) -> dict[str, Any]:
    """生成初始 manifest。"""

    return {
        "schema_version": SCHEMA_VERSION,
        "skill_root": str(root),
        "template_id": template_id,
        "source_template": source.relative_to(root).as_posix(),
        "working_script": f"{template_id}.py",
        "template_sha256": checksum,
        "color_role": contract.color_role,
        "status": "initialized",
        "role_map": ROLE_MAP_NAME,
        "runs": [],
    }


def _write_json_if_missing(path: Path, payload: dict[str, Any]) -> str:
    if path.exists():
        return "skipped"
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
    return "created"


def initialize(template_id: str, workspace: Path, force: bool) -> dict[str, str]:
    """执行初始化并返回各文件状态。"""

    root = skill_root()
    if template_id not in BUILTIN_CONTRACTS:
        raise ValueError(
            f"模板 {template_id!r} 尚未接入完整工作流；当前已注册: "
            f"{sorted(BUILTIN_CONTRACTS)}"
        )
    contract = BUILTIN_CONTRACTS[template_id]
    source = template_path(root, template_id)
    if not source.is_file():
        raise FileNotFoundError(f"模板不存在: {source}")

    expected = [
        workspace / DATA_DIRNAME,
        workspace / FIGURES_DIRNAME,
        workspace / ".yuankong",
        workspace / f"{template_id}.py",
        workspace / ROLE_MAP_NAME,
        workspace / ".yuankong" / "manifest.json",
    ]
    existing = [path for path in expected if path.exists()]
    if existing and not force:
        raise FileExistsError(
            "目标工作区已包含任务文件，使用 --force 可在不覆盖现有文件的前提下"
            "补齐缺失项"
        )

    create_workspace(workspace)
    working_script = workspace / f"{template_id}.py"
    script_status = "skipped"
    if not working_script.exists():
        working_script.write_bytes(source.read_bytes())
        script_status = "created"

    role_map = workspace / ROLE_MAP_NAME
    mapping_status = _write_json_if_missing(role_map, starter_mapping())

    checksum = sha256_file(source)
    manifest_file = workspace / ".yuankong" / "manifest.json"
    manifest_status = "skipped"
    if not manifest_file.exists():
        manifest = build_manifest(
            root, source, template_id, checksum, contract
        )
        write_manifest(workspace, manifest)
        manifest_status = "created"

    return {
        "workspace": str(workspace),
        "working_script": script_status,
        "role_map": mapping_status,
        "manifest": manifest_status,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", required=True, help="模板 ID，对应 templates/<id>.py")
    parser.add_argument("--workspace", required=True, help="任务工作区路径")
    parser.add_argument(
        "--force",
        action="store_true",
        help="允许工作区已存在；只补齐缺失文件，不覆盖已有适配结果",
    )
    args = parser.parse_args()

    try:
        result = initialize(args.id, Path(args.workspace), args.force)
    except (FileExistsError, FileNotFoundError, ValueError) as exc:
        print(f"error: {exc}")
        raise SystemExit(1)
    for key, value in result.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
