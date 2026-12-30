"""Draws paper/figure.png from the same data as the animated page. Run from the project folder: python paper/figure.py"""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from reading_page import study

COLORS = ["#1f5fa8", "#d9730d", "#2e8b57", "#7a7a7a"]
HATCH = ["", "//", "..", ""]
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#dde4ec", "axes.axisbelow": True})
CHAPTERS = [0, 2]


def draw(ax, c):
    for k, t in enumerate(c["traces"]):
        if c.get("bar"):
            w = 0.8 / len(c["traces"])
            at = [i - 0.4 + w * (k + 0.5) for i in range(len(t["x"]))]
            ax.bar(at, t["y"], w * 0.92, color=COLORS[k], hatch=HATCH[k], edgecolor="white", linewidth=0.5, label=t["name"])
            ax.set_xticks(range(len(t["x"])), [x.replace(" (", "\n(") for x in t["x"]])
        else:
            dash = "--" if t.get("dash") else "-"
            ax.plot(t["x"], t["y"], dash, color=COLORS[k], lw=1.8, label=t["name"])
    ax.set(xlabel=c["x"], ylabel=c["y"], ylim=c["yr"])
    if c.get("xr"):
        ax.set_xlim(c["xr"])
    if len(c["traces"]) > 1:
        ax.legend(frameon=False, ncols=2, loc="lower left", bbox_to_anchor=(0, 1), borderaxespad=0.1)


if __name__ == "__main__":
    chapters = study()["chapters"]
    fig, axes = plt.subplots(len(CHAPTERS), 1, figsize=(3.6, 2.35 * len(CHAPTERS)), layout="constrained")
    for ax, k in zip(axes, CHAPTERS):
        draw(ax, chapters[k])
    fig.savefig(ROOT / "paper" / "figure.png", dpi=250)
