"""Draws figures/animation.gif from the numbers of the reading page. Needs matplotlib. Run: python animate.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

from reading_page import study

HERE = Path(__file__).resolve().parent
COLORS = ["#1f5fa8", "#d9730d", "#2e8b57", "#7a7a7a"]
STEPS, HOLD = 45, 25
plt.rcParams.update({"font.size": 11, "legend.fontsize": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#dde4ec", "axes.axisbelow": True})


def panel(ax, chapter):
    """Prepares one chart and returns a function that draws it up to the share f."""
    traces, moves = chapter["traces"], []
    if chapter.get("bar"):
        names, width = traces[0]["x"], 0.8 / len(traces)
        for k, t in enumerate(traces):
            place = [i + (k - (len(traces) - 1) / 2) * width for i in range(len(names))]
            boxes = ax.bar(place, [0] * len(names), width * 0.92, color=COLORS[k], label=t["name"])
            texts = [ax.text(x, 0, "", ha="center", va="bottom", fontsize=9) for x in place]

            def move(f, boxes=boxes, texts=texts, y=t["y"]):
                for box, text, v in zip(boxes, texts, y):
                    box.set_height(f * v)
                    text.set_y(f * v)
                    text.set_text(f"{f * v:.{chapter.get('dec', 1)}f}")
            moves.append(move)
        ax.set_xticks(range(len(names)), [n.replace(" (", "\n(") for n in names])
        ax.grid(axis="x", visible=False)
    else:
        for k, t in enumerate(traces):
            curve, = ax.plot([], [], "--" if t.get("dash") else "-", color=COLORS[k], lw=2, label=t["name"])

            def move(f, curve=curve, x=t["x"], y=t["y"]):
                n = max(1, round(f * len(x)))
                curve.set_data(x[:n], y[:n])
            moves.append(move)
        ax.set_xlim(chapter["xr"])
    ax.set_ylim(chapter["yr"])
    ax.set_xlabel(chapter["x"])
    ax.set_ylabel(chapter["y"])
    ax.set_title(chapter["h"], loc="left", fontsize=12, fontweight="bold", pad=24 if len(traces) > 1 else 8)
    if len(traces) > 1:
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncols=4, frameon=False, borderaxespad=0.2)
    return lambda f: [m(f) for m in moves]


def main():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), layout="constrained")
    left, right = [panel(ax, c) for ax, c in zip(axes, study()["chapters"])]
    fig.canvas.draw()
    fig.set_layout_engine("none")  # keep the layout, so every frame is drawn quickly

    def draw(k):
        left(min(1, (k + 1) / STEPS))
        right(min(1, max(0, (k + 1 - STEPS) / STEPS)))

    (HERE / "figures").mkdir(exist_ok=True)
    FuncAnimation(fig, draw, frames=2 * STEPS + HOLD, init_func=lambda: None).save(
        HERE / "figures" / "animation.gif", writer=PillowWriter(fps=15), dpi=90)


if __name__ == "__main__":
    main()
