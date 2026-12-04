"""科研数据图型选择与输入契约校验。

用三层轻量决策回答"这份数据该画什么图"，不引入重型工作流：
1. 字段结构盘点（客观层）：按 dtype 识别数值 / 分类 / 时间列，统计基数、
   缺失与有限性，产出 DataProfile；
2. 分析意图匹配（语义层）：比较 / 分布 / 构成 / 关系 / 趋势，结合结构查
   决策表推荐图型；dtype 只能圈定候选，最终图型由科学问题确认；
3. 输入契约校验（可行性层）：按模板声明的结构与约束 loud fail，不按列位置
   猜测、不静默兼容。

依赖：pandas（dtype 判断），数值有限性检查用 numpy。规则与契约数据本身是
纯 dataclass，可脱离 DataFrame 读取。

用法
----
from chart_selector import profile_data, select_chart, validate_input, get_contract

profile = profile_data(df)
recommendation = select_chart(df, intent="compare")
result = validate_input(df, get_contract("grouped_bar"))
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field as dc_field
from pathlib import Path

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# 一、角色与意图常量
# ---------------------------------------------------------------------------

ROLE_NUMERIC = "numeric"
ROLE_CATEGORICAL = "categorical"
ROLE_TEMPORAL = "temporal"
ROLES = (ROLE_NUMERIC, ROLE_CATEGORICAL, ROLE_TEMPORAL)

INTENT_COMPARE = "compare"            # 组间大小比较
INTENT_DISTRIBUTION = "distribution"  # 单变量分布
INTENT_COMPOSITION = "composition"    # 部分与整体构成
INTENT_RELATIONSHIP = "relationship"  # 变量间关系
INTENT_TREND = "trend"                # 随时间 / 连续变量的趋势
INTENTS = (
    INTENT_COMPARE,
    INTENT_DISTRIBUTION,
    INTENT_COMPOSITION,
    INTENT_RELATIONSHIP,
    INTENT_TREND,
)

# 规则中表示"任意数量"的通配值。
ANY_COUNT = -1


# ---------------------------------------------------------------------------
# 二、字段画像（第 1 层：结构盘点）
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class FieldProfile:
    """单个字段的客观画像。"""

    name: str
    role: str
    dtype: str
    n_unique: int
    n_missing: int
    all_finite: bool  # 仅数值列有意义：dropna 后是否全部有限


@dataclass(frozen=True)
class DataProfile:
    """整张表的字段画像与按角色分组的列名。"""

    n_rows: int
    n_columns: int
    fields: tuple[FieldProfile, ...]
    numeric: tuple[str, ...]
    categorical: tuple[str, ...]
    temporal: tuple[str, ...]

    def field(self, name: str) -> FieldProfile:
        for item in self.fields:
            if item.name == name:
                return item
        raise KeyError(f"画像中不存在字段: {name!r}")

    def names_by_role(self, role: str) -> tuple[str, ...]:
        return {
            ROLE_NUMERIC: self.numeric,
            ROLE_CATEGORICAL: self.categorical,
            ROLE_TEMPORAL: self.temporal,
        }[role]


def _classify_role(series: pd.Series) -> str:
    """按 dtype 判定字段角色；布尔归为分类，日期归为时间。"""
    if pd.api.types.is_bool_dtype(series):
        return ROLE_CATEGORICAL
    if pd.api.types.is_datetime64_any_dtype(series):
        return ROLE_TEMPORAL
    if pd.api.types.is_numeric_dtype(series):
        return ROLE_NUMERIC
    return ROLE_CATEGORICAL


def profile_data(
    df: pd.DataFrame,
    categorical_names: set[str] | None = None,
) -> DataProfile:
    """只读盘点数据，不修改源表。

    categorical_names：强制按分类处理的列名集合。数字编码的分类（如 0/1 组别）
    dtype 仍是数值，机器无法自动识别语义，需调用方显式声明。
    """
    if df.columns.duplicated().any():
        dup = df.columns[df.columns.duplicated()].tolist()
        raise ValueError(f"存在重复列名，无法可靠映射字段: {dup}")

    forced = set(categorical_names or ())
    unknown = forced - set(df.columns)
    if unknown:
        raise KeyError(f"categorical_names 含不存在的列: {sorted(unknown)}")

    fields: list[FieldProfile] = []
    numeric: list[str] = []
    categorical: list[str] = []
    temporal: list[str] = []

    for name in df.columns:
        series = df[name]
        role = ROLE_CATEGORICAL if name in forced else _classify_role(series)
        if role == ROLE_NUMERIC:
            clean = series.dropna()
            all_finite = bool(np.isfinite(clean.to_numpy(dtype=float)).all())
        else:
            all_finite = True
        fields.append(
            FieldProfile(
                name=str(name),
                role=role,
                dtype=str(series.dtype),
                n_unique=int(series.nunique(dropna=True)),
                n_missing=int(series.isna().sum()),
                all_finite=all_finite,
            )
        )
        if role == ROLE_NUMERIC:
            numeric.append(str(name))
        elif role == ROLE_TEMPORAL:
            temporal.append(str(name))
        else:
            categorical.append(str(name))

    return DataProfile(
        n_rows=len(df),
        n_columns=df.shape[1],
        fields=tuple(fields),
        numeric=tuple(numeric),
        categorical=tuple(categorical),
        temporal=tuple(temporal),
    )


# ---------------------------------------------------------------------------
# 三、决策表与图型推荐（第 2 层：意图匹配）
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class DecisionRule:
    """一条"字段结构 × 意图 -> 图型"决策规则。

    n_categorical 取 ANY_COUNT 表示分类列数量不限；其余计数需精确匹配。
    template_available=False 表示图型已在决策表占位但 templates/ 尚无脚本。
    """

    chart_key: str
    title_zh: str
    n_numeric: int
    n_categorical: int
    n_temporal: int
    intents: frozenset[str]
    template_available: bool
    rationale: str


_DECISION_SPECS: tuple[tuple, ...] = (
    # chart_key, 标题, 数值, 分类, 时间, 意图, 有模板, 理由
    ("bar_chart", "简单柱状图", 1, 1, 0,
     (INTENT_COMPARE,), True, "一个分类维度的组间数值比较，柱高编码取值"),
    ("grouped_bar", "分组柱状图", 1, 2, 0,
     (INTENT_COMPARE,), True, "两个分类维度，主类别内再分组比较"),
    ("pie_chart", "饼图", 1, 1, 0,
     (INTENT_COMPOSITION,), True, "单一分类各水平占整体的比例"),
    ("stacked_bar", "堆叠柱状图", 1, 2, 0,
     (INTENT_COMPOSITION,), True, "主类别内子类别构成，可做 100% 堆叠"),
    ("nested_bar", "嵌套柱状图", 1, 2, 0,
     (INTENT_COMPOSITION,), True, "两级分类的嵌套构成，可带误差棒"),
    ("decay_curve", "衰减曲线图", 1, ANY_COUNT, 1,
     (INTENT_TREND,), True, "数值随时间的变化，分类列可选区分多条曲线"),
    ("histogram", "直方图", 1, 0, 0,
     (INTENT_DISTRIBUTION,), False, "无分类时单变量的频数分布"),
    ("box_chart", "箱线图", 1, ANY_COUNT, 0,
     (INTENT_DISTRIBUTION,), False, "按分类分组的分布形状与离散度"),
    ("line_chart", "折线图", 1, 0, 1,
     (INTENT_TREND,), False, "无分类时数值随时间的趋势"),
)

DECISION_RULES: tuple[DecisionRule, ...] = tuple(
    DecisionRule(
        chart_key=key,
        title_zh=title,
        n_numeric=n_num,
        n_categorical=n_cat,
        n_temporal=n_time,
        intents=frozenset(intents),
        template_available=available,
        rationale=rationale,
    )
    for key, title, n_num, n_cat, n_time, intents, available, rationale
    in _DECISION_SPECS
)


def _matches(rule: DecisionRule, profile: DataProfile) -> bool:
    if len(profile.numeric) != rule.n_numeric:
        return False
    if len(profile.temporal) != rule.n_temporal:
        return False
    if rule.n_categorical != ANY_COUNT and \
            len(profile.categorical) != rule.n_categorical:
        return False
    return True


def list_candidate_charts(profile: DataProfile) -> tuple[DecisionRule, ...]:
    """返回当前结构支持的全部规则，按决策表顺序排列。"""
    return tuple(rule for rule in DECISION_RULES if _matches(rule, profile))


@dataclass(frozen=True)
class ChartRecommendation:
    """图型推荐结果。"""

    chart_key: str
    title_zh: str
    intent: str | None
    template_available: bool
    field_mapping: dict[str, str]
    rationale: str
    alternatives: tuple[str, ...]
    warnings: tuple[str, ...]


def _build_field_mapping(profile: DataProfile) -> dict[str, str]:
    """按角色构造字段映射；不依赖列位置，列名来自画像。"""
    mapping: dict[str, str] = {}
    numeric = profile.numeric
    categorical = profile.categorical
    temporal = profile.temporal

    if numeric:
        mapping["y"] = numeric[0]
    if temporal:
        mapping["time"] = temporal[0]
    if categorical:
        mapping["x"] = categorical[0]
    if len(categorical) >= 2:
        mapping["group"] = categorical[1]
    return mapping


def _structure_warnings(profile: DataProfile) -> list[str]:
    warnings: list[str] = []
    for item in profile.fields:
        if item.n_missing > 0:
            warnings.append(
                f"字段 {item.name!r} 有 {item.n_missing} 个缺失值，"
                "默认不插补、不删除，需按数据契约处理"
            )
        if item.role == ROLE_NUMERIC and not item.all_finite:
            warnings.append(
                f"数值列 {item.name!r} 存在非有限值（Inf/NaN），"
                "绘图前必须处理"
            )
        if item.role == ROLE_CATEGORICAL and item.n_unique > 15:
            warnings.append(
                f"分类列 {item.name!r} 水平数 {item.n_unique} 较多，"
                "建议横向条形或先合并稀有类别"
            )
    return warnings


def select_chart(
    df: pd.DataFrame,
    intent: str | None = None,
    categorical_names: set[str] | None = None,
) -> ChartRecommendation:
    """按结构与意图推荐图型；无意图或意图不匹配时显式报错 / 警告。"""
    profile = profile_data(df, categorical_names)
    candidates = list_candidate_charts(profile)
    if not candidates:
        raise ValueError(
            "当前字段结构没有匹配的图型规则："
            f"{len(profile.numeric)} 数值列、{len(profile.categorical)} 分类列、"
            f"{len(profile.temporal)} 时间列；请检查数据或显式声明数字编码分类"
        )

    if intent is not None and intent not in INTENTS:
        raise ValueError(
            f"未知意图 {intent!r}；可用: {', '.join(INTENTS)}"
        )

    if intent is None:
        rule = candidates[0]
        warnings = [
            "未提供分析意图，dtype 只能圈定候选范围；"
            "请用科学问题（比较/分布/构成/关系/趋势）确认图型"
        ]
    else:
        matched = tuple(r for r in candidates if intent in r.intents)
        if not matched:
            supported = sorted(
                {value for r in candidates for value in r.intents}
            )
            raise ValueError(
                f"当前结构支持的意图为 {supported}，与 {intent!r} 不匹配；"
                "图型必须服从科学问题，不能为套用模板而改意图"
            )
        rule = matched[0]
        warnings = []

    mapping = _build_field_mapping(profile)
    alternatives = tuple(
        r.chart_key for r in candidates if r.chart_key != rule.chart_key
    )
    warnings.extend(_structure_warnings(profile))
    if not rule.template_available:
        warnings.append(
            f"{rule.chart_key} 尚无模板脚本，需新建，不能当作已验证能力调用"
        )

    return ChartRecommendation(
        chart_key=rule.chart_key,
        title_zh=rule.title_zh,
        intent=intent,
        template_available=rule.template_available,
        field_mapping=mapping,
        rationale=rule.rationale,
        alternatives=alternatives,
        warnings=tuple(warnings),
    )


# ---------------------------------------------------------------------------
# 四、输入契约与校验（第 3 层：loud fail）
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class InputContract:
    """模板对输入数据的结构与约束声明（不规定具体列名）。

    字段计数（n_numeric/n_categorical/n_temporal）与取值约束共同构成可执行的
    硬约束；语义层（一行代表什么、单位、有序/名义）写在模板 docstring。
    """

    name: str
    n_numeric: int
    n_categorical: int
    n_temporal: int = 0
    allow_negative: bool = True
    require_positive: bool = False          # 数值列必须全部 > 0（对数轴等）
    require_finite: bool = True            # 数值列必须有限（NaN/Inf 报错）
    allow_missing: bool = True             # False 时任一列有缺失即报错
    require_unique_combinations: bool = False
    require_unique_temporal: bool = False  # 时间列取值唯一（折线 X 不重复）
    min_rows: int = 1
    min_category_levels: int = 1           # 分类列最少水平数（防单水平常量列）
    max_category_levels: int | None = None
    table_shape: str = "long"              # "long"/"wide" 声明
    color_role: str | None = None          # 控制颜色数量的字段角色
    notes: str = ""


@dataclass(frozen=True)
class ValidationResult:
    """契约校验结果；ok 为 False 时 errors 非空，禁止继续渲染。"""

    ok: bool
    contract: str
    errors: tuple[str, ...]
    warnings: tuple[str, ...]
    profile: DataProfile
    field_mapping: dict[str, str] = dc_field(default_factory=dict)


# 预置契约：与 templates/ 下 10 个模板一一对应。
BUILTIN_CONTRACTS: dict[str, InputContract] = {
    "bar_chart": InputContract(
        name="bar_chart",
        n_numeric=1,
        n_categorical=1,
        allow_negative=True,
        require_finite=True,
        min_category_levels=2,
        table_shape="long",
        color_role="x",
        notes="一个分类列 + 一个数值列；负值柱以零基线反向绘制，需在图注说明",
    ),
    "grouped_bar": InputContract(
        name="grouped_bar",
        n_numeric=1,
        n_categorical=2,
        allow_negative=True,
        require_finite=True,
        require_unique_combinations=True,
        table_shape="long",
        color_role="group",
        notes="两个分类列 + 一个数值列；每个 X×分组组合须唯一，重复行会重叠",
    ),
    "box_scatter": InputContract(
        name="box_scatter",
        n_numeric=6,
        n_categorical=0,
        require_finite=True,
        allow_missing=False,
        min_rows=2,
        table_shape="wide",
        color_role="values",
        notes="宽表，每列一个分组的数值观测；不允许 NaN/Inf，列数须与色卡一致",
    ),
    "decay_curve": InputContract(
        name="decay_curve",
        n_numeric=2,
        n_categorical=1,
        allow_negative=True,  # 连续 X（Time）可含负值，归一化 Y 非负
        require_finite=True,
        table_shape="long",
        notes="长表：连续 X + 序列分类 + 归一化值；同一 X 各序列取值，不做统计拟合",
    ),
    "gradient_bar": InputContract(
        name="gradient_bar",
        n_numeric=1,
        n_categorical=2,
        allow_negative=False,
        require_positive=True,
        table_shape="long",
        notes="年份×国家两个分类 + 正值数值；渐变柱按分组渲染，组合须唯一",
    ),
    "hist": InputContract(
        name="hist",
        n_numeric=2,
        n_categorical=0,
        allow_negative=False,
        require_positive=True,
        table_shape="long",
        notes="长表：bin 中心（正）+ 频率（正）；无拟合曲线，等宽分箱",
    ),
    "multifactor_bar": InputContract(
        name="multifactor_bar",
        n_numeric=1,
        n_categorical=2,
        allow_negative=False,
        table_shape="long",
        notes="基因×处理两个分类 + 非负相对表达；无误差棒与显著性字母",
    ),
    "nested_bar": InputContract(
        name="nested_bar",
        n_numeric=1,
        n_categorical=2,
        allow_negative=False,
        table_shape="long",
        notes="样本×波长两个分类 + 非负值；含 SD 误差棒，同心柱由宽到窄叠绘",
    ),
    "pie_chart": InputContract(
        name="pie_chart",
        n_numeric=1,
        n_categorical=1,
        allow_negative=False,
        min_category_levels=2,
        max_category_levels=15,
        table_shape="long",
        notes="一个分类 + 非负百分比；类别唯一，水平数不超过色卡容量",
    ),
    "stacked_bar": InputContract(
        name="stacked_bar",
        n_numeric=1,
        n_categorical=2,
        allow_negative=False,
        require_unique_combinations=True,
        table_shape="long",
        notes="样本×类别两个分类 + 非负丰度；每柱归一化，组合须唯一",
    ),
}


def register_contract(contract: InputContract) -> None:
    """注册新契约或同名覆盖，供后续模板复用。"""
    BUILTIN_CONTRACTS[contract.name.lower()] = contract


def get_contract(name: str) -> InputContract:
    """按名取契约；未注册时报错并列出可选项。"""
    key = name.lower()
    if key not in BUILTIN_CONTRACTS:
        raise KeyError(
            f"未注册的契约: {name!r}；当前可用: "
            f"{', '.join(sorted(BUILTIN_CONTRACTS))}"
        )
    return BUILTIN_CONTRACTS[key]


def validate_input(
    df: pd.DataFrame,
    contract: InputContract,
    categorical_names: set[str] | None = None,
) -> ValidationResult:
    """按契约校验数据；结构不符进 errors，缺失等风险进 warnings。"""
    profile = profile_data(df, categorical_names)
    errors: list[str] = []
    warnings: list[str] = []

    if len(profile.numeric) != contract.n_numeric:
        errors.append(
            f"要求 {contract.n_numeric} 个数值列，实际 "
            f"{len(profile.numeric)} 个：{list(profile.numeric)}"
        )
    if len(profile.categorical) != contract.n_categorical:
        errors.append(
            f"要求 {contract.n_categorical} 个分类列，实际 "
            f"{len(profile.categorical)} 个：{list(profile.categorical)}"
        )
    if len(profile.temporal) != contract.n_temporal:
        errors.append(
            f"要求 {contract.n_temporal} 个时间列，实际 "
            f"{len(profile.temporal)} 个：{list(profile.temporal)}"
        )
    if profile.n_rows < contract.min_rows:
        errors.append(
            f"要求至少 {contract.min_rows} 行，实际 {profile.n_rows} 行"
        )

    if not contract.allow_missing:
        for item in profile.fields:
            if item.n_missing > 0:
                errors.append(
                    f"字段 {item.name!r} 含 {item.n_missing} 个缺失值，"
                    "该图型不允许缺失"
                )

    if contract.require_finite:
        for name in profile.numeric:
            if not profile.field(name).all_finite:
                errors.append(
                    f"数值列 {name!r} 存在非有限值（NaN/Inf），"
                    "绘图前必须处理"
                )

    if not contract.allow_negative:
        for name in profile.numeric:
            minimum = float(df[name].min())
            if minimum < 0:
                errors.append(
                    f"数值列 {name!r} 含负值（最小 {minimum}），"
                    "该图型不允许负值"
                )

    if contract.require_positive:
        for name in profile.numeric:
            minimum = float(df[name].min())
            if minimum <= 0:
                errors.append(
                    f"数值列 {name!r} 必须全部为正（最小 {minimum}），"
                    "零或负值无法通过该变换"
                )

    if contract.require_unique_temporal and profile.temporal:
        for name in profile.temporal:
            duplicated = int(df[name].duplicated().sum())
            if duplicated:
                errors.append(
                    f"时间列 {name!r} 存在 {duplicated} 个重复取值，"
                    "折线 X 必须唯一"
                )

    if contract.require_unique_combinations and profile.categorical:
        duplicated = int(df.duplicated(subset=list(profile.categorical)).sum())
        if duplicated:
            errors.append(
                f"分类组合存在 {duplicated} 个重复行，"
                "柱体会重叠，需先确认数据粒度"
            )

    if contract.max_category_levels is not None:
        for name in profile.categorical:
            levels = profile.field(name).n_unique
            if levels > contract.max_category_levels:
                errors.append(
                    f"分类列 {name!r} 水平数 {levels} 超过上限 "
                    f"{contract.max_category_levels}"
                )

    if contract.min_category_levels > 1:
        for name in profile.categorical:
            levels = profile.field(name).n_unique
            if levels < contract.min_category_levels:
                errors.append(
                    f"分类列 {name!r} 仅 {levels} 个水平，"
                    f"至少需要 {contract.min_category_levels} 个（单水平无方差）"
                )

    warnings.extend(_structure_warnings(profile))
    rule = next(
        (r for r in DECISION_RULES if r.chart_key == contract.name), None
    )
    mapping = _build_field_mapping(profile) if rule else {}

    return ValidationResult(
        ok=not errors,
        contract=contract.name,
        errors=tuple(errors),
        warnings=tuple(warnings),
        profile=profile,
        field_mapping=mapping,
    )


# ---------------------------------------------------------------------------
# 五、命令行入口与自查
# ---------------------------------------------------------------------------

def read_table(input_path: str | Path, sheet: str | int | None = 0) -> pd.DataFrame:
    """读取 CSV 或 Excel；空表直接报错。"""

    path = Path(input_path)
    suffix = path.suffix.lower()
    if suffix == ".csv":
        frame = pd.read_csv(path)
    elif suffix in {".xlsx", ".xls"}:
        frame = pd.read_excel(path, sheet_name=sheet)
    else:
        raise ValueError(f"不支持的输入格式: {suffix}")
    if frame.empty:
        raise ValueError("输入表为空")
    return frame


def _read_table(input_path: str, sheet: str | None) -> pd.DataFrame:
    return read_table(input_path, sheet or 0)


def _self_check() -> None:
    """构造小表覆盖主要推荐与校验路径。"""
    # 1 分类 + 1 数值 -> bar_chart / pie_chart 候选
    df_one = pd.DataFrame(
        {"Type": ["A", "B", "C"], "Value": [10, 20, 15]}
    )
    rec_one = select_chart(df_one, intent="compare")
    assert rec_one.chart_key == "bar_chart"
    assert "pie_chart" in rec_one.alternatives

    # 2 分类 + 1 数值 -> grouped_bar，契约通过
    df_two = pd.DataFrame(
        {
            "Type": ["A", "A", "B", "B"],
            "Sample": ["1", "2", "1", "2"],
            "Value": [3, 5, 4, 6],
        }
    )
    rec_two = select_chart(df_two, intent="compare")
    assert rec_two.chart_key == "grouped_bar"
    ok_result = validate_input(df_two, get_contract("grouped_bar"))
    assert ok_result.ok and not ok_result.errors

    # 重复组合 -> 契约失败
    df_dup = pd.concat([df_two, df_two.iloc[[0]]], ignore_index=True)
    bad_result = validate_input(df_dup, get_contract("grouped_bar"))
    assert not bad_result.ok and bad_result.errors

    # 数字编码分类强制声明
    df_code = pd.DataFrame({"Group": [0, 1, 0], "Value": [1.0, 2.0, 3.0]})
    forced = profile_data(df_code, categorical_names={"Group"})
    assert forced.categorical == ("Group",) and forced.numeric == ("Value",)

    # 无意图给警告；不支持结构报错
    assert select_chart(df_one).warnings
    try:
        select_chart(pd.DataFrame({"A": [1], "B": [2], "C": [3], "D": [4]}))
    except ValueError:
        pass
    else:  # pragma: no cover
        raise AssertionError("不支持结构应报错")
    print("self check passed: 7 paths")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", help="CSV / Excel 文件路径")
    parser.add_argument("--intent", choices=INTENTS, help="分析意图")
    parser.add_argument("--sheet", help="Excel 工作表名，默认第一个")
    parser.add_argument(
        "--categorical",
        help="强制按分类处理的列，逗号分隔",
    )
    args = parser.parse_args()

    if not args.input:
        _self_check()
    else:
        forced = (
            {item.strip() for item in args.categorical.split(",")}
            if args.categorical
            else None
        )
        frame = _read_table(args.input, args.sheet)
        recommendation = select_chart(
            frame, intent=args.intent, categorical_names=forced
        )
        print("推荐图型:", recommendation.chart_key,
              f"({recommendation.title_zh})")
        print("字段映射:", recommendation.field_mapping)
        print("备选:", recommendation.alternatives or "无")
        for warning in recommendation.warnings:
            print("警告:", warning)
