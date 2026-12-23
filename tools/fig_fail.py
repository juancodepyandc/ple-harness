"""Figure 3: dev-set outcome breakdown over the 29 tasks (static PNG).

Each task gets exactly one outcome class, from /home/user/tools/failures.json
({task: class}), with unlisted graded tasks classed by score.
"""
import glob, json, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/kaggle-ple/figures"
INK, INK2, GRID, BLUE = "#191919", "#666666", "#e6e6e6", "#257de0"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})

tasks = sorted(os.listdir("/home/user/ple-data/tasks"))
heavy = set(open("/home/user/runs/heavy.txt").read().split())
best = {}
for f in glob.glob("/home/user/runs/*/results.json"):
    try:
        d = json.load(open(f))
    except Exception:
        continue
    for t in d.get("tasks", []):
        if t.get("measured") and (t["id"] not in best or t["score"] > best[t["id"]]["score"]):
            best[t["id"]] = t
manual = json.load(open("/home/user/tools/failures.json")) if os.path.exists("/home/user/tools/failures.json") else {}

ORDER = ["scored ≥ 0.10", "scored 0.01–0.10", "invalid format (IFC/DXF)", "deliverable broke template schema", "deliverable script crashed",
         "valid file, wrong values", "not run locally (image > disk)"]
cls = {}
for t in tasks:
    if t in manual and best.get(t, {}).get("score", 0) == 0:
        cls[t] = manual[t]
    elif t in best:
        s = best[t]["score"]
        cls[t] = ORDER[0] if s >= 0.10 else ORDER[1] if s > 0 else "valid file, wrong values"
    elif t in heavy:
        cls[t] = ORDER[-1]
    else:
        cls[t] = ORDER[-1]
counts = [sum(1 for v in cls.values() if v == k) for k in ORDER]
COLORS = [BLUE, BLUE] + [INK2] * (len(ORDER) - 3) + ["#bdbdbd"]
keep = [i for i, c in enumerate(counts) if c]
ORDER, counts, COLORS = [ORDER[i] for i in keep], [counts[i] for i in keep], [COLORS[i] for i in keep]

fig, ax = plt.subplots(figsize=(7, 0.45 * len(ORDER) + 1.1), dpi=170)
y = list(range(len(ORDER)))[::-1]
ax.barh(y, counts, color=COLORS, height=0.6)
for yi, c in zip(y, counts):
    ax.text(c + 0.15, yi, str(c), va="center", color=INK, fontsize=9)
ax.set_yticks(y); ax.set_yticklabels(ORDER, color=INK)
ax.set_xlabel("dev tasks (of 29)", color=INK)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.grid(axis="x", color=GRID, linewidth=0.8); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(f"{OUT}/fig4_failure_breakdown.png"); plt.close(fig)
json.dump(cls, open(f"{OUT}/failure_classes.json", "w"), indent=1)
print(dict(zip(ORDER, counts)))
