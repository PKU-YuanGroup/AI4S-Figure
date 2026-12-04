"""Self-contained colormap sunburst chart case (yuankong-plot).

Data provenance: Origin template issue 030; Book621 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python sunburst_chart.py [--output output_stem]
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

CASE_NAME = "sunburst_chart"
ISSUE = 30
PAYLOAD = "eNqNmFt34jYQx7+KDw99SnMAg4G+AUsum2vjZHuaPXkYsGq0sSUqW2Ghp9+9o5EhYGOrT8Hip/F/rhL5p7WQiU5F1vrte2sqRc4FE3nrrBXquWIxlwI/T6UWudqY1YVUrPV21oogB9zyvTXTSq4YfnUvVb5kSnj7lQsuEhBR62zYP/ffzhrZa8UK1j8fHrF/sCw/Qu+Z2WvorHU2GJ2PmvGxznLFgdDeETqDEjrdssXSe2IrPU/4AncMzwOH7hfBcxZ5N1zEkUxpS9+xJVyziAlCOwYdZ0bdXnjxeJ0pYAlR7QNqp7l4/AorMKYGriiEa55vbdQIH5DNlCm+gOxQZrH26VqYQ84y2tR3b5qCgAiI7jYrumQqBbEhlDx8WDAQ5NXDq/eLd/9KuV57rwz2stuO2H5hIgX1jmxQSl0odbnkckg2J8iK0gsFYsGIdOUWV9ZgjXYdr3/EzToGk+J+kQ6bU0J/LSU6xAKDlWm+PV4veMKSmOuU0G5zyT/J1AZ90HOhaBWUNpVQbtGqVZ2RbCQHzeSjLHLrl2JbDVi4Ai6I7DnIS8UYJcwveuezZKc43RQkhxUrsxy8J3oYdO2gOt1s9CLvBpNg0U7Jtv3+oIGUjjVVQ8dKPlXhNJ4goWh1jt6+l2ofb2AL70vUamLQthk4PTpu9Bp4TtTAIXG65Akjsltv7yEt3ukokCuNNWqOCUQbJtvveHSo1lkwsn13GgpBR9wbK5ibR2T79XlBJ4SF/GaBYSI/4L0w2HVWxiPOstTAQztdTystxqSR6s1Sruy0xD2+q6fvcK5t6GNQnt/V5tMJxrZge07pd+wnX0iEg4qf5RJ4ZEojeDyDSj4+a/XONkT55XejqvmcmQppfZEpF7guDs7QoN9UWhNYKurqoFdUQ73QiYItTwjtuEL7vARuBwvSbddgYcpWme8M1lQmMt3BneaUvbwb1xihbYfdsYqZuXsZw92mTIzxEJ8D/2HiHeym1V+Flc/zeLdyJ5VcUCF0Cw317DiJma2wTjFd6tlnLXhWsD0HO4s3q5xI18B8BAV2Ygbto4YvBeGrVBEFoF28vKESvnGWYxsT7LsqTCb8g7xqH126Thq+FpEUjD73R5WrUbUlZ4kXQvIBkVS0w30yXUkRaWW+7A+dlTlb6MJ0MUv28d8X/PHK/hE3DJ2jagPmYoVwUOnTqvBLjUMwxelGfLds/DiIvIYqS3jEo4qvVthRJiC7cVXv5ETm2RpMRyHcb9AQKu7dgng3ZK8IRZN39/iH6pT44+rfF+pu4XJpJfjVgjqQcM9W5iK4p2rN4ZHBketWL4yHkcIzzt4T+l33KTSFdC5tFjpFnGpff/0h1cabSrRAeLv+uvKynbO9jPbRAVrWOwERJxCxbElog9Fn+MF3RnujUuz3fu0WbpjYAIGOqN5znHwIDorargUneA7ikPYuIJPEOxQ8g9jaGx+yzkPrFiRWXC9w1VTIBKMfDm50woQ5XXu7/qoFn2VsPOqVZscdj6KEfWJYLExJ808BRAfNzr/EeAAb17uF0frh9Q092mqWWHrYKGEsYlmAnWatUpBPbZfQO7nFHuB/a0Z08D+KhVLaeMsNNzvIUXyXGkcafvBHpe6r+LOEiDBH0T2tbdz9YXWYHVzWrvA3Aieq7wgP/qCPIVuY8e8PXDS2iMahTminGZ3lSy5XJkr+wBWlkDOlwLtl0tyoKvwJ0QmsjYrAlf1XsBc6PyhlvnqTCTVdO5Bs1yf+T5aa/+745oR6+/c/B2gK6Q=="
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


from matplotlib.patches import Wedge
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize


def make_figure():
    df = validate_case(frame(), 1, 3, allow_negative=False, require_positive=True)
    continents = list(dict.fromkeys(df["Continent"]))
    subregions = list(dict.fromkeys(df["Subregion"]))
    ordered = df.assign(_c=df["Continent"].map({v: i for i, v in enumerate(continents)}),
                        _s=df["Subregion"].map({v: i for i, v in enumerate(subregions)}))
    ordered = ordered.sort_values(["_c", "_s"], kind="stable").reset_index(drop=True)
    total = len(ordered)
    colors = cmap("sunburst_score", ["#A50026", "#F46D43", "#FEE08B", "#66C2A5", "#3288BD", "#5E4FA2"])
    norm = Normalize(vmin=float(df["Score"].min()), vmax=float(df["Score"].max()))
    apply_rc_params("default", extra={"font.size": 6})
    fig, ax = plt.subplots(figsize=(8.0, 7.4))

    def wedge(start, span, radius, width, score, label, min_label_span, fontsize):
        theta1 = np.rad2deg(start - span)
        theta2 = np.rad2deg(start)
        ax.add_patch(Wedge((0, 0), radius, theta1, theta2, width=width,
                           facecolor=colors(norm(score)), edgecolor="white", lw=0.25))
        if np.rad2deg(span) >= min_label_span:
            mid = start - span / 2
            angle = np.rad2deg(mid) % 360
            if radius > 0.9:
                rotation = angle
                if 90 < angle < 270:
                    rotation += 180
            else:
                rotation = angle - 90
                if angle > 180:
                    rotation -= 180
            ha = "center"
            ax.text((radius - width / 2) * np.cos(mid), (radius - width / 2) * np.sin(mid), label,
                    rotation=rotation, rotation_mode="anchor", ha=ha, va="center", fontsize=fontsize)

    cursor = np.pi / 2
    for continent in continents:
        block = ordered[ordered["Continent"] == continent]
        span = 2 * np.pi * len(block) / total
        wedge(cursor, span, 0.42, 0.22, block["Score"].mean(), continent, 18, 7)
        cursor -= span
    cursor = np.pi / 2
    for subregion in list(dict.fromkeys(ordered["Subregion"])):
        block = ordered[ordered["Subregion"] == subregion]
        span = 2 * np.pi * len(block) / total
        wedge(cursor, span, 0.66, 0.23, block["Score"].mean(), subregion, 12, 5)
        cursor -= span
    cursor = np.pi / 2
    for _, row in ordered.iterrows():
        span = 2 * np.pi / total
        wedge(cursor, span, 1.0, 0.33, row["Score"], f"{row['Country']} {row['Score']:.1f}", 0.0, 3.5)
        cursor -= span
    ax.set(xlim=(-1.07, 1.07), ylim=(-1.07, 1.07), aspect="equal")
    ax.axis("off")
    sm = ScalarMappable(norm=norm, cmap=colors)
    fig.colorbar(sm, ax=ax, pad=0.02, shrink=0.62)
    fig.subplots_adjust(left=0.03, right=0.88, bottom=0.03, top=0.98)
    return fig

if __name__ == "__main__":
    main()
