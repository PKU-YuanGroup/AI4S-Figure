"""角色映射解析与校验。

本模块只处理用户显式提供的字段角色配置，不根据列位置猜测字段含义。
模板在渲染前应先调用 ``validate_mapping``，再执行 ``chart_selector``
中的输入契约校验。
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from chart_selector import InputContract, profile_data
from color_palette import PALETTES

SUPPORTED_SCHEMA_VERSIONS = frozenset({"1.0"})
ALLOWED_ROLE_KEYS = frozenset({"x", "y", "group", "time", "values"})
SUPPORTED_LANGUAGES = frozenset({"zh", "en"})


@dataclass(frozen=True)
class RoleMapping:
    """一份经过规范化的角色映射。"""

    schema_version: str
    roles: dict[str, str | tuple[str, ...]]
    categorical_names: tuple[str, ...]
    units: dict[str, str]
    category_order: dict[str, tuple[str, ...]]
    labels: dict[str, str]
    palette: str | None
    language: str
    title: str | None


def _require_dict(value: Any, name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{name} 必须是对象")
    return value


def _normalize_roles(raw: Any) -> dict[str, str | tuple[str, ...]]:
    data = _require_dict(raw, "roles")
    normalized: dict[str, str | tuple[str, ...]] = {}
    for key, value in data.items():
        if not isinstance(key, str):
            raise ValueError("角色名必须是字符串")
        if isinstance(value, str):
            normalized[key] = value
        elif isinstance(value, list) and all(isinstance(item, str) for item in value):
            normalized[key] = tuple(value)
        else:
            raise ValueError(f"角色 {key!r} 必须是字符串或字符串列表")
    return normalized


def _normalize_string_dict(raw: Any, name: str) -> dict[str, str]:
    data = _require_dict(raw, name)
    normalized: dict[str, str] = {}
    for key, value in data.items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise ValueError(f"{name} 的键和值必须都是字符串")
        normalized[key] = value
    return normalized


def _normalize_order_dict(raw: Any) -> dict[str, tuple[str, ...]]:
    data = _require_dict(raw, "category_order")
    normalized: dict[str, tuple[str, ...]] = {}
    for key, value in data.items():
        if not isinstance(key, str) or not isinstance(value, list):
            raise ValueError("category_order 的键必须是字符串，值必须是列表")
        if not all(isinstance(item, str) for item in value):
            raise ValueError(f"分类 {key!r} 的顺序值必须全部是字符串")
        normalized[key] = tuple(value)
    return normalized


def load_mapping(path: str | Path) -> RoleMapping:
    """读取并规范化 role_map.json。"""

    mapping_path = Path(path)
    if not mapping_path.is_file():
        raise FileNotFoundError(f"角色映射文件不存在: {mapping_path}")

    with mapping_path.open("r", encoding="utf-8") as handle:
        raw = json.load(handle)
    if not isinstance(raw, dict):
        raise ValueError("角色映射文件必须是 JSON 对象")

    schema_version = str(raw.get("schema_version", "1.0"))
    categorical_raw = raw.get("categorical_names", [])
    if not isinstance(categorical_raw, list) or not all(
        isinstance(item, str) for item in categorical_raw
    ):
        raise ValueError("categorical_names 必须是字符串列表")

    palette = raw.get("palette")
    if palette is not None and not isinstance(palette, str):
        raise ValueError("palette 必须是字符串或 null")

    title = raw.get("title")
    if title is not None and not isinstance(title, str):
        raise ValueError("title 必须是字符串或 null")

    return RoleMapping(
        schema_version=schema_version,
        roles=_normalize_roles(raw.get("roles", {})),
        categorical_names=tuple(categorical_raw),
        units=_normalize_string_dict(raw.get("units", {}), "units"),
        category_order=_normalize_order_dict(raw.get("category_order", {})),
        labels=_normalize_string_dict(raw.get("labels", {}), "labels"),
        palette=palette,
        language=str(raw.get("language", "zh")),
        title=title,
    )


def _validate_role_references(
    df: Any,
    mapping: RoleMapping,
    profile: Any,
    columns: set[str],
    errors: list[str],
    warnings: list[str],
) -> None:
    for key, value in mapping.roles.items():
        if key not in ALLOWED_ROLE_KEYS:
            errors.append(f"未知角色: {key!r}")
            continue
        if key == "values":
            if not isinstance(value, tuple) or not value:
                errors.append("角色 values 必须是非空字符串列表")
                continue
            if len(set(value)) != len(value):
                errors.append("角色 values 中存在重复字段")
            for column in value:
                if column not in columns:
                    errors.append(f"角色 values 引用了不存在的字段: {column!r}")
        elif not isinstance(value, str) or value not in columns:
            errors.append(f"角色 {key!r} 引用了不存在的字段: {value!r}")

    for column in mapping.categorical_names:
        if column not in columns:
            errors.append(f"categorical_names 引用了不存在的字段: {column!r}")

    for column, unit in mapping.units.items():
        if column not in columns:
            errors.append(f"units 引用了不存在的字段: {column!r}")
        elif column not in profile.numeric:
            errors.append(f"units 只能声明在数值列上: {column!r}")
        elif not unit.strip():
            errors.append(f"字段 {column!r} 的单位不能为空")

    for column, order in mapping.category_order.items():
        if column not in columns:
            errors.append(f"category_order 引用了不存在的字段: {column!r}")
            continue
        if column not in profile.categorical:
            errors.append(f"category_order 只能声明在分类列上: {column!r}")
            continue
        actual = set(df[column].dropna().astype(str).unique())
        unknown = [item for item in order if item not in actual]
        if unknown:
            errors.append(f"分类列 {column!r} 中不存在这些类别: {unknown}")
        missing = tuple(sorted(actual - set(order)))
        if missing:
            warnings.append(f"分类列 {column!r} 有未声明顺序的类别: {missing}")

    for key in mapping.labels:
        if key not in ALLOWED_ROLE_KEYS:
            errors.append(f"labels 包含未知角色: {key!r}")


def _validate_contract_roles(contract: InputContract, mapping: RoleMapping,
                             errors: list[str]) -> None:
    if contract.table_shape == "wide":
        values = mapping.roles.get("values")
        if not isinstance(values, tuple):
            errors.append("宽表模板必须使用 values 字段列表")
        elif len(values) != contract.n_numeric:
            errors.append(
                f"宽表要求 {contract.n_numeric} 个数值字段，实际绑定 {len(values)} 个"
            )
        if any(key != "values" for key in mapping.roles):
            errors.append("宽表模板只能声明 values 角色")
        return

    if contract.table_shape != "long":
        errors.append(f"不支持的表形态: {contract.table_shape!r}")
        return

    if "values" in mapping.roles:
        errors.append("长表模板不能使用 values 角色")

    required: set[str] = set()
    if contract.n_numeric >= 1:
        required.add("y")
    if contract.n_categorical >= 1 or contract.n_numeric >= 2:
        required.add("x")
    if contract.n_categorical >= 2:
        required.add("group")
    if contract.n_temporal >= 1:
        required.add("time")

    for role in sorted(required):
        if role not in mapping.roles:
            errors.append(f"长表模板缺少必填角色: {role!r}")


def _validate_palette(mapping: RoleMapping, errors: list[str]) -> None:
    """只检查色卡是否注册；容量由 color_palette.get_colors 守卫。"""

    if mapping.palette is None:
        return
    if mapping.palette.lower() not in PALETTES:
        errors.append(f"未登记的色卡: {mapping.palette!r}")


def validate_mapping(
    df: Any,
    contract: InputContract,
    mapping: RoleMapping,
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """校验角色映射，返回 (errors, warnings)。"""

    errors: list[str] = []
    warnings: list[str] = []

    if mapping.schema_version not in SUPPORTED_SCHEMA_VERSIONS:
        errors.append(
            f"不支持的 schema_version: {mapping.schema_version!r}，"
            f"当前支持: {sorted(SUPPORTED_SCHEMA_VERSIONS)}"
        )
    if mapping.language not in SUPPORTED_LANGUAGES:
        errors.append(f"language 必须是 {sorted(SUPPORTED_LANGUAGES)} 之一")

    columns = {str(column) for column in df.columns}
    profile = profile_data(df, set(mapping.categorical_names))
    _validate_role_references(df, mapping, profile, columns, errors, warnings)
    _validate_contract_roles(contract, mapping, errors)
    _validate_palette(mapping, errors)
    return tuple(errors), tuple(warnings)


def resolve_columns(mapping: RoleMapping) -> dict[str, str | tuple[str, ...]]:
    """返回模板可直接使用的角色字段。"""

    return dict(mapping.roles)


def label_for(mapping: RoleMapping, role: str, default: str) -> str:
    """返回角色标签；未显式声明时使用默认值。"""

    return mapping.labels.get(role, default)
