"""Figure 1: harness architecture (static PNG)."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/kaggle-ple/figures"
BLUE, BLUE_L, INK, INK2, LINE = "#257de0", "#e8f1fc", "#191919", "#666666", "#9a9a9a"
plt.rcParams.update({"font.family": "DejaVu Sans"})

fig, ax = plt.subplots(figsize=(9, 5.2), dpi=170)
ax.set_xlim(0, 100); ax.set_ylim(0, 60); ax.axis("off")


def box(x, y, w, h, title, body, accent=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                facecolor=BLUE_L if accent else "white",
                                edgecolor=BLUE if accent else LINE, linewidth=1.4))
    ax.text(x + 1.2, y + h - 1.6, title, fontsize=9.5, fontweight="bold", color=INK, va="top")
    ax.text(x + 1.2, y + h - 5.4, body, fontsize=7.6, color=INK2, va="top", linespacing=1.35)


def arrow(x1, y1, x2, y2, label=None):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=LINE, lw=1.2, shrinkA=0, shrinkB=0))
    if label:
        vert = abs(x1 - x2) < 0.1
        ax.text((x1 + x2) / 2 + (1.0 if vert else 0), (y1 + y2) / 2 + (0 if vert else 0.9), label, fontsize=7, color=INK2, ha="left" if vert else "center", va="center" if vert else "bottom")


# Left: task side
box(1, 40, 20, 16, "Task container", "project folder\n(PDF, DWG, IFC, XLSX)\nbash · files · MCP tools")
box(1, 18, 20, 16, "Grader", "scripts + LLM judge\nread deliverables\n(never seen by harness)")
# Centre: agent loop
box(28, 31, 26, 25, "Agent loop (reference)", "tool calls, streaming\ncontext compaction\n(150k; 90k on dev model)\ndeadline handling\n/tmp/notes.md survives\ncompaction")
# Right: our four layers
box(61, 46, 37, 11, "1  Engineering workflow prompt", "extract all docs → checklist → early full draft\n→ count with code → cite every number", True)
box(61, 33, 37, 11, "2  Deliverable checkpoints", "35 / 60 / 80 % of budget + rounds 25…120\nmissing or untouched starter file → forced writes", True)
box(61, 20, 37, 11, "3  Checking-engineer gate", "first 'done' with >15 min left → reopen files,\nrecompute key numbers, fix gaps", True)
box(61, 7, 37, 11, "4-5  Template and format validation", "templates are a contract: keys, sheets, layers\nIFC/DXF built with their libraries, run like the checker", True)
# Model
box(28, 7, 26, 17, "Model endpoint", "MODEL_* / OPENAI_* env only\ndev: Nemotron 3 Ultra (free)\nStage 2: Claude Opus 5.5\nretry 404 / 408 / 429 / 5xx")

arrow(21, 48, 28, 48, "WebSocket")
arrow(41, 31, 41, 24.2, "chat + tools")
arrow(54, 51, 61, 51)
arrow(54, 38, 61, 38)
arrow(61, 25, 54, 33.5)
arrow(61, 12, 54, 31.8)
arrow(11, 40, 11, 34, "deliverables")
ax.text(79.5, 58.6, "added by this harness", fontsize=8, color=BLUE, ha="center", fontweight="bold")
fig.tight_layout(); fig.savefig(f"{OUT}/fig1_architecture.png"); plt.close(fig)
print("ok")
