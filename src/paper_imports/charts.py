"""Draw the README chart from the database."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from paper_imports import DB_PATH, ROOT
from paper_imports.analysis import run_sql

INK, MUTED, HIGHLIGHT, OTHER = "#191919", "#666666", "#257de0", "#b8b8b8"

ORIGINS = """
SELECT origin, COUNT(*) AS shipments FROM v_paper_sourcing
WHERE market = 'Chile' {extra}
GROUP BY origin ORDER BY shipments, origin DESC
"""


def save_charts(path: Path = DB_PATH, folder: Path = ROOT / "docs" / "images") -> None:
    folder.mkdir(parents=True, exist_ok=True)
    panels = [
        ("All paper products", run_sql(ORIGINS.format(extra=""), path)),
        (
            "Printing & writing paper only",
            run_sql(ORIGINS.format(extra="AND category = 'Printing & writing paper'"), path),
        ),
    ]
    fig, axes = plt.subplots(
        1, 2, figsize=(10, 4.6), sharex=True, gridspec_kw={"wspace": 0.4}, facecolor="white"
    )
    for ax, (title, data) in zip(axes, panels):
        total = data["shipments"].sum()
        colors = [HIGHLIGHT if origin == "Brazil" else OTHER for origin in data["origin"]]
        bars = ax.barh(data["origin"], data["shipments"], color=colors, height=0.62)
        labels = [f"{n}  ({n / total:.0%})" for n in data["shipments"]]
        ax.bar_label(bars, labels=labels, padding=5, color=INK, fontsize=9)
        ax.set_title(f"{title} ({total} records)", loc="left", fontsize=11, color=INK)
        ax.set_xlim(0, 12.5)
        ax.set_ylim(-0.6, len(panels[0][1]) - 0.4)  # same bar thickness in both panels
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, colors=INK, labelsize=9.5)
        ax.set_xticks([])
    # Fewer origins in the second panel: start its bars from the top, like the first.
    axes[1].set_ylim(len(panels[1][1]) - 0.4 - len(panels[0][1]), len(panels[1][1]) - 0.4)
    fig.suptitle(
        "Chile's paper sourcing looks spread out, until you look at printing paper",
        x=0.02, ha="left", fontsize=14, fontweight="bold", color=INK,
    )
    fig.text(
        0.02, 0.01,
        "Shipment records by country of origin. Small sample: describes these records, "
        "not Chile's total imports.",
        fontsize=8.5, color=MUTED,
    )
    fig.subplots_adjust(left=0.11, right=0.98, top=0.83, bottom=0.08)
    fig.savefig(folder / "chile_sourcing.png", dpi=160)
    plt.close(fig)
