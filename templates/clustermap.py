"""Self-contained clustered correlation heatmap with full analysis pipeline (yuankong-plot).

Full workflow:
  Layer 1 (raw input): wide feature table, rows = observations, cols = numeric features
  Layer 2 (analysis): Pearson correlation matrix, validated and exported as Excel
  Layer 3 (visualization): hierarchical clustered heatmap, 600dpi JPG

Embedded demo data is digitized approximate coefficients from Nature Fig.1c.
External CSV/XLSX feature tables are supported for real analysis.

Usage:
  python clustermap.py                         # run self-contained demo
  python clustermap.py --input raw_features.xlsx --output result/corr_analysis
"""

from __future__ import annotations

import argparse
import base64
import json
import sys
import tempfile
import zlib
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
from chart_selector import InputContract, register_contract, validate_input
from journal_formats import apply_rc_params

CASE_NAME = "clustermap"
DEMO_FEATURES = [
    "Circularity",
    "Solidity",
    "EFC ratio",
    "Aspect ratio",
    "Minor axis",
    "Convex area",
    "Area",
    "Major axis",
    "Perimeter"
]
DEMO_RAW = [
    [-0.2009, -0.0585, -0.0971,  0.3265, -0.0593,  0.0069,  0.0158,  0.1593,  0.0735],
    [-0.3573, -0.3934, -0.5439,  0.1410, -0.0694,  0.0538, -0.0174,  0.0923,  0.0696],
    [ 0.0357, -0.0396, -0.0530, -0.0972, -0.1206, -0.0805, -0.1651, -0.1387, -0.1477],
    [-0.3215, -0.3370, -0.2746,  0.1560,  0.0575,  0.0516,  0.1511,  0.1653,  0.1782],
    [-0.2297, -0.0851,  0.0805,  0.4233, -0.0999,  0.1554,  0.1303,  0.3109,  0.2166],
    [ 0.0055,  0.1476, -0.0192,  0.0231, -0.1157, -0.1838, -0.1361, -0.1244, -0.1407],
    [-0.1230, -0.0104,  0.0146,  0.1676, -0.2380,  0.0054, -0.0736,  0.0640, -0.0075],
    [-0.2824, -0.3333, -0.2506,  0.2167, -0.1102,  0.0410, -0.0163,  0.1087,  0.0739],
    [ 0.0177, -0.0992,  0.1108, -0.1318, -0.4674, -0.5339, -0.5458, -0.4802, -0.5270],
    [ 0.2610,  0.0337, -0.0254, -0.5247,  0.1799, -0.1213, -0.0696, -0.2973, -0.1927],
    [ 0.1718,  0.2312,  0.0023, -0.0264,  0.3354,  0.3090,  0.2798,  0.1954,  0.2461],
    [ 0.1755,  0.2327,  0.3460, -0.0037, -0.2150, -0.2582, -0.2465, -0.2181, -0.2558],
    [ 0.0578,  0.0213,  0.0998,  0.0591,  0.3206,  0.3752,  0.3606,  0.3161,  0.3422],
    [ 0.3516,  0.2679,  0.1186, -0.2933,  0.0527, -0.0527, -0.1433, -0.2399, -0.1894],
    [ 0.4031,  0.1547,  0.4106, -0.3574,  0.5151,  0.3139,  0.3744,  0.1113,  0.2310],
    [-0.1151, -0.0189, -0.0548,  0.1357,  0.1348,  0.2903,  0.2824,  0.3104,  0.2948],
    [ 0.2995,  0.5674,  0.2840, -0.2052, -0.1764, -0.3591, -0.2573, -0.3435, -0.3446],
    [-0.1270, -0.1913, -0.0892,  0.0689, -0.0876, -0.0731, -0.0633, -0.0353, -0.0248],
    [ 0.1341,  0.0215,  0.2232, -0.0941,  0.2061,  0.0748,  0.1594,  0.0355,  0.1026],
    [-0.1563, -0.1112, -0.2826,  0.0161, -0.0426, -0.0145, -0.0194,  0.0083,  0.0018]
]
_payload = json.dumps({"columns": DEMO_FEATURES, "data": DEMO_RAW}).encode("utf-8")
DEMO_PAYLOAD = base64.b64encode(zlib.compress(_payload)).decode("ascii")


# --------------------------
# Layer 1: Raw data loading and validation
# --------------------------
def load_raw_data(input_path: str | None = None) -> pd.DataFrame:
    """Load external feature table or embedded demo data."""
    if input_path is None:
        obj = json.loads(zlib.decompress(base64.b64decode(DEMO_PAYLOAD)).decode("utf-8"))
        return pd.DataFrame(obj["data"], columns=obj["columns"])

    path = Path(input_path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")
    if path.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(path, index_col=0)
    elif path.suffix.lower() == ".csv":
        df = pd.read_csv(path, index_col=0)
    else:
        raise ValueError("Only .csv/.xlsx input files are supported")
    return df


def validate_raw_data(df: pd.DataFrame) -> pd.DataFrame:
    """Input contract guard for Layer 1 raw feature table."""
    numeric_df = df.select_dtypes(include=[np.number]).copy()
    if numeric_df.shape[1] < 2:
        raise ValueError("At least 2 numeric feature columns are required for correlation analysis")

    contract = InputContract(
        name=f"{CASE_NAME}_raw",
        n_numeric=numeric_df.shape[1],
        n_categorical=0,
        allow_negative=True,
        require_finite=False,
        allow_missing=True,
        min_rows=2,
        table_shape="wide",
        notes="Layer 1: rows=observations, columns=numeric features, missing values allowed",
    )
    register_contract(contract)
    result = validate_input(numeric_df.reset_index(drop=True), contract)
    if not result.ok:
        raise ValueError(f"Raw data contract violated: {result.errors}")
    return numeric_df


def preprocess_features(df: pd.DataFrame) -> pd.DataFrame:
    """Remove constant columns and return clean feature matrix."""
    variances = df.var(axis=0, skipna=True)
    valid_cols = variances[variances > 1e-12].index.tolist()
    if len(valid_cols) < 2:
        raise ValueError("No non-constant features remain after preprocessing")
    dropped = [col for col in df.columns if col not in valid_cols]
    if dropped:
        print(f"Dropped constant columns (zero variance): {dropped}")
    return df[valid_cols]


# --------------------------
# Layer 2: Correlation matrix computation and validation
# --------------------------
def compute_correlation(df: pd.DataFrame) -> pd.DataFrame:
    """Compute Pearson correlation matrix (pairwise complete observations)."""
    corr = df.corr(method="pearson")
    # Numerical stability: clip tiny floating errors
    corr = corr.clip(lower=-1.0, upper=1.0)
    return corr


def validate_correlation(corr: pd.DataFrame) -> pd.DataFrame:
    """Validate Layer 2 matrix mathematical properties and input contract."""
    n_features = corr.shape[0]
    contract = InputContract(
        name=f"{CASE_NAME}_corr",
        n_numeric=n_features,
        n_categorical=0,
        allow_negative=True,
        require_finite=True,
        allow_missing=False,
        min_rows=n_features,
        table_shape="wide",
        notes="Layer 2: symmetric Pearson correlation matrix, range [-1, 1], diagonal=1",
    )
    register_contract(contract)
    result = validate_input(corr.reset_index(drop=True), contract)
    if not result.ok:
        raise ValueError(f"Correlation matrix contract violated: {result.errors}")

    # Hard mathematical checks
    if not np.allclose(corr.values, corr.values.T, atol=1e-10):
        raise ValueError("Correlation matrix is not symmetric")
    if not np.allclose(np.diag(corr), 1.0, atol=1e-10):
        raise ValueError("Correlation matrix diagonal values are not 1.0")
    if corr.values.min() < -1.0 or corr.values.max() > 1.0:
        raise ValueError("Correlation values exceed valid [-1, 1] range")
    return corr


# --------------------------
# Layer 3: Clustered heatmap plotting
# --------------------------
def plot_clustermap(corr: pd.DataFrame):
    """Render hierarchical clustered heatmap and return ClusterGrid."""
    apply_rc_params("default", extra={
        "font.family": "Arial",
        "font.size": 11,
        "xtick.labelsize": 11,
        "ytick.labelsize": 11
    })
    sns.set_style("white")

    g = sns.clustermap(
        corr,
        cmap="PiYG",
        vmin=-1,
        vmax=1,
        method="average",
        metric="euclidean",
        linewidths=0,
        cbar_kws={"ticks": [-1, 0, 1]},
        figsize=(8.71, 8.0),
        tree_kws={"linewidth": 1.2}
    )

    # 手动精确布局（分数坐标按参考图 405x372 像素比例标定）
    H_L, H_B, H_W, H_H = 0.2444, 0.2608, 0.5086, 0.5538
    g.ax_heatmap.set_position([H_L, H_B, H_W, H_H])
    g.ax_row_dendrogram.set_position([0.1481, H_B, 0.0914, H_H])
    g.ax_col_dendrogram.set_position([H_L, 0.8387, H_W, 0.1075])
    g.ax_cbar.set_position([0.0889, 0.7957, 0.0296, 0.1640])

    # x 轴标签竖排
    plt.setp(g.ax_heatmap.get_xticklabels(), rotation=90, ha="center", va="top")

    # y 轴特征标签移到热图右侧
    g.ax_heatmap.yaxis.tick_right()
    g.ax_heatmap.yaxis.set_label_position("right")
    plt.setp(g.ax_heatmap.get_yticklabels(), rotation=0)

    # 色条：刻度在右，"Pearson" 竖排在左（从下往上读）
    g.ax_cbar.yaxis.tick_right()
    g.ax_cbar.yaxis.set_label_position("left")
    g.ax_cbar.set_ylabel("Pearson", rotation=270, labelpad=14, fontsize=12)
    return g


# --------------------------
# Full pipeline entry
# --------------------------
def run_pipeline(input_path: str | None, output_stem: str) -> tuple[Path, Path]:
    """Execute full 3-layer analysis, return paths of matrix and figure."""
    # Layer 1
    raw_df = load_raw_data(input_path)
    raw_clean = validate_raw_data(raw_df)
    feature_df = preprocess_features(raw_clean)
    print(f"Layer 1: {feature_df.shape[0]} observations, {feature_df.shape[1]} features")

    # Layer 2
    corr_matrix = compute_correlation(feature_df)
    corr_matrix = validate_correlation(corr_matrix)
    matrix_path = Path(f"{output_stem}_corr_matrix.xlsx")
    matrix_path.parent.mkdir(parents=True, exist_ok=True)
    corr_matrix.to_excel(matrix_path)
    print(f"Layer 2: correlation matrix exported to {matrix_path}")

    # Layer 3
    grid = plot_clustermap(corr_matrix)
    figure_path = Path(f"{output_stem}.jpg")
    grid.savefig(
        figure_path,
        dpi=600,
        bbox_inches=None,
        pil_kwargs={"quality": 95, "subsampling": 0}
    )
    plt.close(grid.fig)
    print(f"Layer 3: 600dpi heatmap exported to {figure_path}")
    return matrix_path, figure_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default=None, help="Path to raw feature CSV/XLSX (Layer 1)")
    parser.add_argument(
        "--output",
        default=str(Path(tempfile.gettempdir()) / CASE_NAME),
        help="Output path prefix for matrix and figure"
    )
    args = parser.parse_args()
    run_pipeline(args.input, args.output)


if __name__ == "__main__":
    main()
