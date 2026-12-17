"""Draw results/top_problems.png from results/shares_by_app.csv (written by run_all.py).

One small panel per app: its 5 most common problem categories (excluding `other`),
as the share of that app's negative reviews. Dark blue = category confirmed by the
human check; light blue = not confirmed (low confidence or too few to judge).
The two blues are a two-step ordinal ramp (more vs less certain), checked with the
dataviz palette validator (--ordinal, light surface): all checks pass.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle  # noqa: E402

ROOT = Path(__file__).parent
APPS = [("flo", "Flo"), ("clue", "Clue"), ("lively", "Lively"),
        ("natural_cycles", "Natural Cycles"), ("oura", "Oura"), ("whoop", "WHOOP")]
TOP = 5
CONFIRMED = "#257de0"
NOT_CONFIRMED = "#84b9f3"
TEXT = "#191919"
TEXT2 = "#666666"
GRID = "#e7e7e7"
BAR_H = 0.56          # share of each row's slot
END_RADIUS_PX = 8     # rounded data-end, in image pixels (dpi 200, about 4px at half size)
XMAX = 70
DPI = 200


def top_rows(rows, app, n=TOP):
    mine = [r for r in rows if r["app"] == app and r["category"] != "other"]
    return sorted(mine, key=lambda r: (-int(r["count"]), r["category"]))[:n]


def rounded_bar(ax, y, width, color):
    """Horizontal bar: square at the baseline, rounded at the data end."""
    px_per_x = ax.transData.transform((1, 0))[0] - ax.transData.transform((0, 0))[0]
    px_per_y = abs(ax.transData.transform((0, 1))[1] - ax.transData.transform((0, 0))[1])
    rx = min(END_RADIUS_PX / px_per_x, width / 2)
    aspect = px_per_x / px_per_y  # makes the corner circular on screen
    ax.add_patch(FancyBboxPatch((0, y - BAR_H / 2), width, BAR_H,
                                boxstyle=f"round,pad=0,rounding_size={rx}",
                                mutation_aspect=aspect, linewidth=0, facecolor=color))
    ax.add_patch(Rectangle((0, y - BAR_H / 2), min(width, rx), BAR_H,
                           linewidth=0, facecolor=color))  # square baseline end


def draw(src=ROOT / "results" / "shares_by_app.csv", out=ROOT / "results" / "top_problems.png"):
    with open(src, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    plt.rcParams.update({"font.size": 10, "text.color": TEXT, "axes.labelcolor": TEXT2,
                         "xtick.color": TEXT2, "ytick.color": TEXT})
    fig, axes = plt.subplots(2, 3, figsize=(13, 6.6), sharex=True, dpi=DPI)
    panels = []
    for ax, (app, name) in zip(axes.flat, APPS):
        top = top_rows(rows, app)[::-1]  # largest at the top
        ys = list(range(len(top)))
        ax.set_yticks(ys, [r["category"] for r in top])
        ax.set_ylim(-0.6, len(top) - 0.4)
        ax.set_xlim(0, XMAX)
        ax.set_title(f"{name}  (n = {int(top[0]['n_reviews']):,})", loc="left",
                     fontsize=11, fontweight="bold", color=TEXT)
        ax.xaxis.grid(True, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(axis="both", length=0)
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
        panels.append((ax, top, ys))
    for ax in axes[1]:
        ax.set_xlabel("share of the app's negative reviews (1 to 3 stars)")
    fig.suptitle("Cycle-app reviewers complain most about price; Oura's about the app and ring not working",
                 x=0.01, y=0.99, ha="left", fontsize=14, fontweight="bold", color=TEXT)
    fig.text(0.01, 0.915, "Top 5 problems per app, as a share of its negative reviews (1 to 3 stars)",
             ha="left", fontsize=10.5, color=TEXT2)
    fig.legend(handles=[Patch(facecolor=CONFIRMED, linewidth=0, label="confirmed by human check"),
                        Patch(facecolor=NOT_CONFIRMED, linewidth=0,
                              label="not confirmed (low confidence or too few to judge)")],
               loc="upper right", bbox_to_anchor=(0.995, 0.935), ncol=2, frameon=False, fontsize=9.5)
    fig.text(0.01, 0.005, "A review can have two problems, so shares can add up to more than 100%. "
             "\"other\" left out. App Store and Google Play combined.", fontsize=8.5, color=TEXT2)
    fig.tight_layout(rect=(0, 0.03, 1, 0.89))
    fig.canvas.draw()  # final layout first, so the rounded ends are measured in real pixels
    for ax, top, ys in panels:
        for y, r in zip(ys, top):
            s = float(r["share"]) * 100
            rounded_bar(ax, y, s, CONFIRMED if r["check_status"] == "ok" else NOT_CONFIRMED)
            ax.text(s + 1, y, f"{s:.0f}%", va="center", fontsize=9, color=TEXT)
    fig.savefig(out, dpi=DPI, facecolor="white")
    plt.close(fig)
    return out


if __name__ == "__main__":
    print(draw())
