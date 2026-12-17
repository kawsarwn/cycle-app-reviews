"""Draw results/top_problems.png from results/shares_by_app.csv (written by run_all.py).

One small panel per app: its 5 most common problem categories (excluding `other`),
as the share of that app's negative reviews. Solid bars = category confirmed by the
human check; light hatched bars = not confirmed (low confidence or too few to judge).
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = Path(__file__).parent
APPS = [("flo", "Flo"), ("clue", "Clue"), ("lively", "Lively"),
        ("natural_cycles", "Natural Cycles"), ("oura", "Oura"), ("whoop", "WHOOP")]
TOP = 5
BLUE = "#257de0"
LIGHT = "#cfe2f8"
TEXT = "#191919"
TEXT2 = "#666666"
GRID = "#e6e6e6"


def top_rows(rows, app, n=TOP):
    mine = [r for r in rows if r["app"] == app and r["category"] != "other"]
    return sorted(mine, key=lambda r: (-int(r["count"]), r["category"]))[:n]


def draw(src=ROOT / "results" / "shares_by_app.csv", out=ROOT / "results" / "top_problems.png"):
    with open(src, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    plt.rcParams.update({"font.size": 10, "text.color": TEXT, "axes.labelcolor": TEXT2,
                         "xtick.color": TEXT2, "ytick.color": TEXT})
    fig, axes = plt.subplots(2, 3, figsize=(13, 6.6), sharex=True)
    for ax, (app, name) in zip(axes.flat, APPS):
        top = top_rows(rows, app)[::-1]  # largest at the top
        n = top[0]["n_reviews"]
        y = range(len(top))
        shares = [float(r["share"]) * 100 for r in top]
        confirmed = [r["check_status"] == "ok" for r in top]
        ax.barh(y, shares, height=0.62,
                color=[BLUE if c else LIGHT for c in confirmed],
                edgecolor=[BLUE] * len(top), linewidth=0.8,
                hatch=None)
        for bar, c in zip(ax.patches, confirmed):
            if not c:
                bar.set_hatch("////")
        for yi, s in zip(y, shares):
            ax.text(s + 1, yi, f"{s:.0f}%", va="center", fontsize=9, color=TEXT)
        ax.set_yticks(list(y), [r["category"] for r in top])
        ax.set_title(f"{name}  (n = {int(n):,})", loc="left", fontsize=11, fontweight="bold", color=TEXT)
        ax.set_xlim(0, 70)
        ax.xaxis.grid(True, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(axis="y", length=0)
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    for ax in axes[1]:
        ax.set_xlabel("share of the app's negative reviews (1 to 3 stars)")
    fig.suptitle("Cycle-app reviewers complain most about price; Oura's about the app and ring not working",
                 x=0.01, y=0.99, ha="left", fontsize=14, fontweight="bold", color=TEXT)
    fig.text(0.01, 0.915, "Top 5 problems per app, as a share of its negative reviews (1 to 3 stars)",
             ha="left", fontsize=10.5, color=TEXT2)
    fig.legend(handles=[Patch(facecolor=BLUE, edgecolor=BLUE, label="confirmed by human check"),
                        Patch(facecolor=LIGHT, edgecolor=BLUE, hatch="////",
                              label="not confirmed (low confidence or too few to judge)")],
               loc="upper right", bbox_to_anchor=(0.995, 0.935), ncol=2, frameon=False, fontsize=9.5)
    fig.text(0.01, 0.005, "A review can have two problems, so shares can add up to more than 100%. "
             "\"other\" left out. App Store and Google Play combined.", fontsize=8.5, color=TEXT2)
    fig.tight_layout(rect=(0, 0.03, 1, 0.89))
    fig.savefig(out, dpi=200, facecolor="white")
    plt.close(fig)
    return out


if __name__ == "__main__":
    print(draw())
