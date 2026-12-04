"""Self-contained chord diagram case (yuankong-plot).

Data provenance: Origin template issue 005; Book218 / Direction of Trade Statistics.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python chord_diagram.py [--output output_stem]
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
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
import pastel_palette  # noqa: F401
import quint_palette  # noqa: F401
from chart_selector import InputContract, register_contract, validate_input
from color_palette import Palette, get_colors, get_semantic_color, register_palette
from journal_formats import apply_rc_params, export_figure

CASE_NAME = "chord_diagram"
ISSUE = 5
PAYLOAD = "eNplls+KZTUQxt/lrpuQqtSflK+huBl60YyNm9GBcXol7hQEQReiLhQEsdEBhREXunF8GW87voXfuecmJzl3d7n5Tqryqy9V+fDw+OmTu/fe/+DwxqPDm0/vnj2+PVwd3rp59u7tc/x4++bJ3e3h+urwzs3zG0geHf7589fjt39h6eH3r04/SqEsKatWv74a1o+v/jj98PBsKQeRTesPH39x/PGn46cvli2EcnLLWmbJN/cP3/1yuCIpzCWFBc2C/75/cfpBlKNKqka2S+KHn1/f/3388v5wJVbcU60muyBfv1wkn7xEqiVEU/EcMUlef/bb6Ycxu6bQGjSt//vq89MPoapIgyXsdNaGqCu5iEUKDll36IINFpklJyf1STDQElbnZNV3QRqtauZJJHKRab3B0lo4OUfILoeBFYAmE0jKHGJjRREkSclAdNI0WKXCE4BFnOdNOi3XQgnILJ9wNwadFmV3pFo5fI3RFW0vopAKYxSr2WfFxsuNvCYu7HWO04ChKifzVN8l0u0VxpJQM5R+EgzISFGXBKOieHOUgVlmhY9hY2eeRA1arQWXSWrkmAUNGpViQilIs+sJ63bQDZyooDYw40pl1DR0qg5y2TMg7zUtqiGIpCKMIl3s092mkUoOcdpLuuFEcyK2LPUi0uC5AudXKnS29RhrQFhYF0BqyntZg7gUGqVwigtJw6gohaeopV2C82k2hEXgBnCuVmZFA2gVdSCqsltv8DgzRwJBU5s3GK6yBs5sRsUnSSMnxmqpFM1W5yCD8bIVQ6Io06wZqVHAVm4OI0+ahoxKcE3ZxPJ8mu47ySUW61rmk6KlOBAzRl+qEtPyNiYqwSc2LTZWdRkRaBXzl8OAcPTdtfdvy+32VuGczg7ddh4BLWdzlfnzjY6wWLK1BH29kVHFx2Fz7EbFC0ZBquuphpAdioNKIqP9em9gmHnAHvv1Pg8w1xJ6ysX3Gxs0noDZLxRnPJisGfdF9uvdYlEi8bkdjd9vfLgs7fEyRL9vFU0NHWC/3ihhoHqtqcZ6D7aNN++o4vKLOp1nxaDpDQvNF2XEZFwzGTUNF8a/Ztis2Pm1MW20MUPG6BAV3VYvZWdwii1SMdj2IqXe2HArEvoar1diymjjwLGkRFnzRaxuMl9GulfcsYuzdYqY2Di/cFk7bfu2Qyx5MUvN0MUk6FeQlsdFDsygeYeGD08k9KPAPrrbYbAbI4WExlRCZ00bCOy2TFt0rWm9Gw4NEZ2XbZ3pF99jWHPCEVh2OWxMMCN9AW8586Tp95IrNsmK18GJZ/t/eFqYMR5aLqqzosNSKZIwZus687ugD0eAXg6qtHpo22HwWfFYehOJ86w5H9YFcwxFRbA5SreY1fClA5wNvaUxGEzRvPAEr8q+O8zGDO8wvKUsCshPmv64xZvClnkFL15ff/Q/WBYE0Q=="
DATA = json.loads(zlib.decompress(base64.b64decode(PAYLOAD)).decode("utf-8"))


def frame(key: str | None = None) -> pd.DataFrame:
    obj = DATA if key is None else DATA[key]
    return pd.DataFrame(obj["data"], columns=obj["columns"])


def validate_case(df: pd.DataFrame, n_numeric: int, n_categorical: int,
                  n_temporal: int = 0, suffix: str = "",
                  allow_negative: bool = True, require_positive: bool = False,
                  allow_missing: bool = False, unique: bool = False,
                  min_rows: int = 1) -> pd.DataFrame:
    contract = InputContract(
        name=CASE_NAME + suffix,
        n_numeric=n_numeric,
        n_categorical=n_categorical,
        n_temporal=n_temporal,
        allow_negative=allow_negative,
        require_positive=require_positive,
        require_finite=True,
        allow_missing=allow_missing,
        require_unique_combinations=unique,
        min_rows=min_rows,
        table_shape="long",
        notes="Built-in Origin Book data; validate the plotting table before rendering",
    )
    register_contract(contract)
    result = validate_input(df, contract)
    if not result.ok:
        raise ValueError(f"Input contract violated: {result.errors}")
    return df


def palette(name: str, colors, description="Case palette"):
    register_palette(Palette(name, tuple(colors), description))
    return get_colors(name)


def cmap(name: str, colors, description="Case continuous palette"):
    palette(name, colors, description)
    return LinearSegmentedColormap.from_list(name, get_colors(name))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(Path(tempfile.gettempdir()) / CASE_NAME),
                        help="output path without .jpg")
    args = parser.parse_args()
    fig = make_figure()
    path = export_figure(fig, "default", args.output)[0]
    plt.close(fig)
    print("Case:", CASE_NAME, "| Origin issue:", ISSUE)
    print("Exported:", path)


from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch, Wedge


def make_figure():
    df = validate_case(frame(), 1, 2, allow_negative=False, require_positive=True)
    nodes = list(dict.fromkeys(df["Source"].tolist() + df["Target"].tolist()))
    total = {node: df.loc[df["Source"] == node, "Value"].sum() + df.loc[df["Target"] == node, "Value"].sum()
             for node in nodes}
    combined = get_colors("pastel_01", n=4) + get_colors("quint_01", n=5) + [get_semantic_color("signal")]
    colors = palette("chord_nodes", combined[:len(nodes)])
    gap = np.deg2rad(3.0)
    available = 2 * np.pi - gap * len(nodes)
    grand_total = sum(total.values())
    spans = {node: available * total[node] / grand_total for node in nodes}
    starts = {}
    cursor = np.pi / 2
    for node in nodes:
        starts[node] = cursor
        cursor += spans[node] + gap
    outgoing = {node: 0.0 for node in nodes}
    incoming = {node: 0.0 for node in nodes}
    apply_rc_params("default", extra={"font.size": 7})
    fig, ax = plt.subplots(figsize=(7.4, 7.0))
    for i, node in enumerate(nodes):
        ax.add_patch(Wedge((0, 0), 1.08, np.rad2deg(starts[node]),
                           np.rad2deg(starts[node] + spans[node]), width=0.075,
                           facecolor=colors[i], edgecolor="white", lw=0.4))
        mid = starts[node] + spans[node] / 2
        ax.text(1.23 * np.cos(mid), 1.23 * np.sin(mid), node, ha="center", va="center", fontsize=8)
        ax.text(1.13 * np.cos(mid), 1.13 * np.sin(mid), f"{total[node]/1000:.1f}k",
                ha="center", va="center", fontsize=5.5)
    vmax = float(df["Value"].max())
    for _, row in df.iterrows():
        source, target, value = row["Source"], row["Target"], float(row["Value"])
        a = starts[source] + spans[source] * (outgoing[source] + value / 2) / total[source]
        b = starts[target] + spans[target] * (incoming[target] + value / 2) / total[target]
        outgoing[source] += value
        incoming[target] += value
        path = MplPath([(np.cos(a), np.sin(a)), (0, 0), (np.cos(b), np.sin(b))],
                    [MplPath.MOVETO, MplPath.CURVE3, MplPath.CURVE3])
        ax.add_patch(PathPatch(path, fill=False, color=colors[nodes.index(source)],
                               lw=0.25 + 5.0 * np.sqrt(value / vmax), alpha=0.32))
    ax.set(xlim=(-1.34, 1.34), ylim=(-1.34, 1.34), aspect="equal")
    ax.axis("off")
    fig.subplots_adjust(left=0.03, right=0.97, bottom=0.03, top=0.93)
    return fig

if __name__ == "__main__":
    main()
