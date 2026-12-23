"""Writeup figures from the dev-run results (static PNGs, light surface)."""
import glob, json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/kaggle-ple/figures"
BLUE, INK, INK2, GRID = "#257de0", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2})

best = {}
for f in glob.glob("/home/user/runs/*/results.json"):
    try:
        d = json.load(open(f))
    except Exception:
        continue
    for t in d.get("tasks", []):
        if t.get("measured") and (t["id"] not in best or t["score"] > best[t["id"]]["score"]):
            best[t["id"]] = t

def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)

# Figure 2a: score per dev task
rows = sorted(best.values(), key=lambda t: t["score"])
fig, ax = plt.subplots(figsize=(7, 0.32 * len(rows) + 1.2), dpi=160)
ax.barh([t["id"] for t in rows], [t["score"] for t in rows], color=BLUE, height=0.6)
for i, t in enumerate(rows):
    ax.text(t["score"] + 0.004, i, f"{t['score']:.3f}", va="center", color=INK, fontsize=8)
mean = sum(t["score"] for t in rows) / len(rows)
ax.axvline(0.138, color=INK2, linestyle="--", linewidth=1)
ax.text(0.138, len(rows) - 0.4, " qualifying mean 0.138", color=INK2, fontsize=8, va="bottom")
ax.set_xlabel(f"dev score (mean over {len(rows)} graded tasks: {mean:.3f})")
style(ax)
fig.tight_layout(); fig.savefig(f"{OUT}/fig2_scores_by_task.png"); plt.close(fig)

# Figure 2b: score vs wall-clock and tokens (one panel each, same y axis)
pts = [t for t in best.values() if t.get("seconds") and t.get("tokens")]
fig, axes = plt.subplots(1, 2, figsize=(8, 3.2), dpi=160, sharey=True)
for ax, key, label in ((axes[0], "seconds", "agent wall-clock (min)"), (axes[1], "tokens", "input tokens (millions)")):
    xs = [t["seconds"] / 60 if key == "seconds" else t["tokens"]["input"] / 1e6 for t in pts]
    ax.scatter(xs, [t["score"] for t in pts], s=36, color=BLUE, edgecolor="white", linewidth=1.5, zorder=3)
    ax.set_xlabel(label); style(ax); ax.grid(axis="y", color=GRID, linewidth=0.8)
axes[0].set_ylabel("dev score")
fig.tight_layout(); fig.savefig(f"{OUT}/fig3_score_vs_cost.png"); plt.close(fig)
print(len(rows), "tasks, mean", round(mean, 3))
