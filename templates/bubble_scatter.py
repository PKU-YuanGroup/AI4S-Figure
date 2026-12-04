"""Self-contained bubble scatter case (yuankong-plot).

Data provenance: Origin template issue 018; Book1 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python bubble_scatter.py [--output output_stem]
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

CASE_NAME = "bubble_scatter"
ISSUE = 18
PAYLOAD = "eNo1lUmKJUcMhu9S60eiKTT4Kk0tGtsLg4dF2+AB392f4mGoTvplhiKkf4p/Pr7/7ec/fvn128d3Xz7+/Hh9/MW/bz/9/ePH5+vjh6+/f+X9l3pipMW8cqLsvORRM/E2j46o6pfWY2mSfbSOan++vug8omGdaq3TTlUMn3NUVNXqpfZEnkk7noeqLTpP+nR1exp1FHl49zFKeLBNP6k1KTElx+Yepc+Ua062Twg7PyLjJiEmxW72YomVapbIKT4UZc4Y4mUt3dF1OzxdNdOaIqL5Un9MJyODNtQt3mXMM2yeZSELRzKD0W/4oXt7zXPEMzP47DFbpY8mx5uF+464k6nSklRKT+hL4zljan4yC9S2qB7nt9noCWCh6JgAs4AHuOtiuIBzBuNJ3CJ7xMxFlp6MxfBE8tVqmILn0lURdgK+juXZqtgGg9+HLmSWZFA5Ebww/oqpgqJpZjPvizyIASr/7zNgFjtW55yOtKqktl/MMArCPCpT/K0NIFAYpJ83GMUYbkjKE6pj0bCMnkOjcWa2Kh/eoIVLTwdVA9+z6B0GbQY78HUgeYqdaqvYh+nbTAGWObbDibbyA1702FccjBiOPhlsLsnpGQNggYjlgjjFNx4NaX32rNBFlO5kLl9Uwc3ITpadyxeMdgUkQgdQAWIXWOkYwoNBqvJhGIy0GI7UCmoVOUaNHOUlh602cUsi0JXPwvE2FA5zkIo9jJXIr9NoDC7xyjnSiBz6S+5g2IcR5eqetnYwaLLtpnHm8b7qbdyNdJl1i87ThjVwiuO862Xnswt/dY9fpwA8S9YB0NxvJRIaGA7AaXAHw8tZnIVVlwTEkZS0l3p55B6GohEUi9Tx2D0MbWMjcTRP8+eqHq0wGr6rk+8WCZsxkF9V5dIMwF4HbgDR5pUPL0A+7Yp+hbj+QilwBa7+HuxkMZpljp+VFLCWhm7c2bXykBvqwwikgtQqCmRQAkflbvPSBgzd5bXR1e9kK/FtxKpT7LrS8sKpQBtrFLyFDvg1VfGW4UqQCUkfOLyuDBkLcmQqKm2xIORyLSelduYtDdjNRisI3a7mZYNsGn0FLK568RlBUSX0M+8YRYdkjdcG27oS1o9weNbsupUG6k1oJ9Et4kYA2GJHW//MnGvL5mzwQwcImDxOUspXnPSwO7zFoegMvpzebrbVxiNDsWGybDOgBhOMAAkbvHkOcg68oBak/KoeWk+2IliFjn52GyM52F/eSnxcFP1gMfR4Lo6wCvPYcpavQ5QcBLdX2M3r5k4pUnN3IcpvXuPAvdJwYnvsVIrVZP2Me/4PNsUOVJDJuu66t2LtLcZkem+9DYmNO+zd8Q422B3kn6uxpasW0yJascAGP4lN9JL6WBAG/R0bKyYci3Hq5jz9GngGB5zB/2wstRF2yELMct3FmKCDYll7I4oRJcgWZSnh5St5rtOQvWO4LOvezGQbkkoSQrjD7s28muM23UsClW2PgMfljM54nJs29Ct7dUVxq9jF/SANOcOtonb9hSE2/hhE/fPz3/8AeprLfA=="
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


def make_figure():
    df = validate_case(frame(), 3, 0, allow_negative=False, require_positive=True)
    values = df["size"].to_numpy(dtype=float)
    colors = cmap("bubble_scatter_scale", ["#440154", "#463480", "#26828E", "#4AC16D", "#FDE725"])
    apply_rc_params("default", extra={"font.size": 9, "axes.labelsize": 11,
                                      "xtick.labelsize": 9, "ytick.labelsize": 9})
    fig, ax = plt.subplots(figsize=(6.8, 5.0))
    sizes = 40 + 650 * (values - values.min()) / (values.max() - values.min())
    ax.scatter(df["x"], df["y"], s=sizes, c=values, cmap=colors,
               edgecolors="white", linewidths=0.5, alpha=0.94)
    ax.set(xlabel="x-axis", ylabel="y-axis", xlim=(0, 21), ylim=(0, 1.2))
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(True)
    fig.subplots_adjust(left=0.11, right=0.98, bottom=0.11, top=0.91)
    return fig

if __name__ == "__main__":
    main()
