# Task 015
# 8 Parts = 1. Heatmap: a colored grid, 1 row per model, 1 column per k. shows where each model starts to fail.
# 2. Size curves: model size against the score, 1 line per k.
# 3. Capacity: model size against k* (how many instructions a model can handle).
# 4. Shape of the drop: the real scores, the best-fit curve, and the knee.
# 5. Baseline vs real: the score we predicted from the solo rates against the real score.
# 6. Type groups: how each kind of instruction holds up as k grows.
# 7. Trade-offs: which kinds survive in long lists and which drop.
# 8. Position: start, middle and end of the list.
# (the paid-model chart comes later, with the paid models)

# reads the csv files in results/ (made by analyze.py). no model calls, free.
# each part saves 1 png in figures/. run: python figures.py   or 1 part: python figures.py 1

import csv
import sys
from pathlib import Path

import matplotlib

# draw to files only, no window
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

from config import FIGURES_DIR, K_LEVELS, MODELS, RESULTS_DIR


# Helpers: colors, style, reading and saving

# 1 fixed color per model (never changes between charts). checked for colorblind safety.
COLORS = {
    "Llama 3.1 8B": "#257de0",   # blue
    "Llama 3.3 70B": "#f47230",  # orange
    "Gemma 3 4B": "#00b894",     # aqua
    "Gemma 3 12B": "#f2a600",    # yellow
    "Gemma 3 27B": "#ee7fac",    # magenta
}
# 1 marker per family, so the family can be seen without color: llama = circle, gemma = square
MARKERS = {"llama": "o", "gemma": "s"}

# text and lines in gray, so the data stands out
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"

# blue from light (low score) to dark (high score), for the heatmap
BLUES = LinearSegmentedColormap.from_list(
    "blues", ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"])

plt.rcParams.update({
    "font.size": 10, "text.color": TEXT, "axes.labelcolor": TEXT_2, "axes.edgecolor": GRID,
    "xtick.color": TEXT_2, "ytick.color": TEXT_2, "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.dpi": 200,
})


def read(name):
    # 1 csv from results/ as a list of rows (dicts)
    with open(Path(RESULTS_DIR) / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def models_by_size():
    # the models that have results, smallest first: gemma 4B, llama 8B, gemma 12B, gemma 27B, llama 70B
    have = {r["model"] for r in read("main_table.csv")}
    return sorted([m for m in MODELS if m["name"] in have], key=lambda m: m["size"])


def save(fig, name):
    Path(FIGURES_DIR).mkdir(exist_ok=True)
    file = Path(FIGURES_DIR) / name
    fig.savefig(file, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved {file}")


# Part 1

# 2 heatmaps side by side: left = % of instructions followed, right = % of prompts fully passed.
# rows = models, smallest at the top. columns = k. dark blue = high score, light = low.
# every box shows its number, so the chart can be read without the colors.

def part1_heatmap():
    table = [r for r in read("main_table.csv") if r["answers"] == "all"]
    models = models_by_size()
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))

    for ax, column, title in [(axes[0], "inst_strict", "Instructions followed (%)"),
                              (axes[1], "prompt_strict", "Prompts fully passed (%)")]:
        # grid of numbers: 1 row per model, 1 column per k
        grid = [[float(next(r[column] for r in table if r["model"] == m["name"] and int(r["k"]) == k))
                 for k in K_LEVELS] for m in models]
        image = ax.imshow(grid, cmap=BLUES, vmin=0, vmax=100, aspect="auto")

        # the number in each box: white on dark boxes, black on light ones
        for i, row in enumerate(grid):
            for j, value in enumerate(row):
                # normal rounding (74.5 -> 75). python's own rounding would give 74 (it rounds .5 to even)
                ax.text(j, i, str(int(value + 0.5)), ha="center", va="center", fontsize=9,
                        color="white" if value >= 55 else TEXT)

        # white gaps between the boxes
        ax.set_xticks([x - 0.5 for x in range(1, len(K_LEVELS))], minor=True)
        ax.set_yticks([y - 0.5 for y in range(1, len(models))], minor=True)
        ax.grid(which="minor", color="white", linewidth=2)
        ax.tick_params(which="both", length=0)
        for spine in ax.spines.values():
            spine.set_visible(False)

        ax.set_xticks(range(len(K_LEVELS)), [str(k) for k in K_LEVELS])
        # model names only on the left chart (the right one has the same rows)
        ax.set_yticks(range(len(models)), [m["name"] for m in models] if ax is axes[0] else [])
        ax.set_xlabel("k (number of instructions)")
        ax.set_title(title, loc="left", fontsize=11, color=TEXT)

    # 1 color bar for both, from 0 to 100
    bar = fig.colorbar(image, ax=axes, fraction=0.025, pad=0.02)
    bar.outline.set_visible(False)
    bar.ax.tick_params(length=0, colors=TEXT_2)
    fig.suptitle("Scores fall as instructions are added (strict, 50 prompts per box)", x=0.06, ha="left",
                 fontsize=12, color=TEXT, y=1.03)
    save(fig, "1_heatmap.png")


# Helpers for parts 2 to 8

# 1 color per family, for the charts that draw a family as 1 line (not the same as the model colors)
FAMILY_COLORS = {"llama": "#6a4ce2", "gemma": "#008a17"}   # violet, green
FAMILY_NAMES = {"llama": "Llama", "gemma": "Gemma"}
GROUP_NAMES = {
    "change_case": "Case (capitals, lowercase)", "detectable_content": "Content (placeholders, P.S.)",
    "detectable_format": "Format (bullets, sections, title)", "keywords": "Keywords (include, avoid, letters)",
    "language": "Language", "length_constraints": "Length (words, sentences, paragraphs)",
    "punctuation": "Punctuation (no commas)", "startend": "Start and end (quotes, end phrase)",
}


def style(ax, title=None):
    # light grid behind the data, title on the left
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    if title:
        ax.set_title(title, loc="left", fontsize=10, color=TEXT)


def k_axis(ax, labels=None):
    # k on a log scale (1, 2, 3, 5, 8, 13 are about equally far apart), with the real k as labels
    ax.set_xscale("log")
    ax.set_xticks(K_LEVELS, labels or [str(k) for k in K_LEVELS])
    ax.minorticks_off()
    ax.set_xlim(0.85, 15.5)


def size_axis(ax, models):
    # model size in billions, on a log scale
    ax.set_xscale("log")
    sizes = sorted({m["size"] for m in models})
    ax.set_xticks(sizes, [f"{s:g}B" for s in sizes])
    ax.minorticks_off()


def model_line(ax, model, x, y, low=None, high=None, label=True, **extra):
    # 1 model as a line with its color and family marker, and its 95% range as a light band
    color = COLORS[model["name"]]
    ax.plot(x, y, color=color, linewidth=2, marker=MARKERS[model["family"]], markersize=6,
            markeredgecolor="white", markeredgewidth=1, label=model["name"] if label else None, **extra)
    if low is not None:
        ax.fill_between(x, low, high, color=color, alpha=0.12, linewidth=0)


def number(r, column):
    return float(r[column])


# Part 2

# size curves: does a bigger model follow more instructions, at each k?
# 1 small chart per k. x = model size, y = % of instructions followed (strict), with the 95% range.
# 1 line per family, so llama and gemma are compared only inside their own family.

def part2_size_curves():
    table = [r for r in read("main_table.csv") if r["answers"] == "all"]
    models = models_by_size()
    fig, axes = plt.subplots(2, 3, figsize=(11, 6.2), sharey=True)
    for ax, k in zip(axes.flat, K_LEVELS):
        for family in ["llama", "gemma"]:
            fam = [m for m in models if m["family"] == family]
            rows = [next(r for r in table if r["model"] == m["name"] and int(r["k"]) == k) for m in fam]
            x = [m["size"] for m in fam]
            y = [number(r, "inst_strict") for r in rows]
            low = [number(r, "inst_strict_cluster_low") for r in rows]
            high = [number(r, "inst_strict_cluster_high") for r in rows]
            color = FAMILY_COLORS[family]
            ax.fill_between(x, low, high, color=color, alpha=0.12, linewidth=0)
            ax.plot(x, y, color=color, linewidth=2, marker=MARKERS[family], markersize=6,
                    markeredgecolor="white", label=FAMILY_NAMES[family])
        size_axis(ax, models)
        style(ax, f"k = {k}")
        ax.set_ylim(50, 100)
    for ax in axes[:, 0]:
        ax.set_ylabel("Instructions followed (%)")
    for ax in axes[1]:
        ax.set_xlabel("Model size (billions of parameters)")
    axes[0, 0].legend(frameon=False, loc="lower right")
    fig.suptitle("Bigger models follow more instructions, most clearly at high k (bands = 95% range)",
                 x=0.06, ha="left", fontsize=12, color=TEXT)
    fig.tight_layout()
    save(fig, "2_size_curves.png")


# Part 3

# capacity: k* (the k where a model fully passes fewer than half the prompts) against model size.
# 1 point per model with its 95% range, a thin line joins the models of 1 family.

def part3_capacity():
    table = [r for r in read("capacity.csv") if r["check"] == "strict"]
    models = models_by_size()
    fig, ax = plt.subplots(figsize=(7, 4.4))
    for family in ["llama", "gemma"]:
        fam = [m for m in models if m["family"] == family]
        rows = [next(r for r in table if r["model"] == m["name"]) for m in fam]
        ax.plot([m["size"] for m in fam], [number(r, "k_star") for r in rows], color=FAMILY_COLORS[family],
                linewidth=1, zorder=1, label=f"{FAMILY_NAMES[family]} family")
    for m in models:
        r = next(r for r in table if r["model"] == m["name"])
        k, low, high = number(r, "k_star"), number(r, "k_star_low"), number(r, "k_star_high")
        ax.errorbar(m["size"], k, yerr=[[k - low], [high - k]], fmt=MARKERS[m["family"]], color=COLORS[m["name"]],
                    markersize=8, markeredgecolor="white", elinewidth=1.5, capsize=0, zorder=2)
        # direct label next to each point
        ax.annotate(f"{m['name']}\nk* = {k:.1f}", (m["size"], k), xytext=(8, -4), textcoords="offset points",
                    fontsize=8, color=TEXT_2, va="center")
    size_axis(ax, models)
    style(ax)
    ax.set_xlim(3, 140)
    ax.set_ylim(2, 5.5)
    ax.set_xlabel("Model size (billions of parameters)")
    ax.set_ylabel("k* (instructions before < 50% fully passed)")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("Every model handles only about 3 to 4 instructions; 9x the size adds about 1 (strict, 95% range)",
                 loc="left", fontsize=11, color=TEXT)
    save(fig, "3_capacity.png")


# Part 4

# shape of the drop: for each model, the real % of prompts fully passed (points with 95% range),
# and the 3 fitted shapes (linear, exponential, cliff). the best shape is drawn solid, the others thin.
# the knee (the step where the score falls the most per added instruction) is shaded.

def part4_shape():
    table = [r for r in read("shape.csv") if r["score"] == "prompts"]
    main = [r for r in read("main_table.csv") if r["answers"] == "all"]
    models = models_by_size()
    curves = {
        "linear": lambda k, a, b: a - b * k,
        "exponential": lambda k, a, b: a * np.exp(-b * k),
        "cliff": lambda k, a, b: 1 / (1 + np.exp(b * (np.log(k) - a))),
    }
    fig, axes = plt.subplots(1, len(models), figsize=(13, 3.6), sharey=True)
    smooth = np.linspace(1, 13, 200)
    for ax, m in zip(axes, models):
        r = next(r for r in table if r["model"] == m["name"])
        before, after = [int(x) for x in r["knee"].split("->")]
        ax.axvspan(before, after, color="#efefef", zorder=0)
        for shape, formula in curves.items():
            y = 100 * np.clip(formula(smooth, number(r, f"{shape}_a"), number(r, f"{shape}_b")), 0, 1)
            best = shape == r["best"]
            ax.plot(smooth, y, color=TEXT if best else "#b3b3b3", linewidth=2 if best else 1,
                    linestyle="-" if best else {"linear": ":", "exponential": "--", "cliff": "-."}[shape],
                    label=shape, zorder=2)
        rows = [next(x for x in main if x["model"] == m["name"] and int(x["k"]) == k) for k in K_LEVELS]
        y = [number(x, "prompt_strict") for x in rows]
        low = [number(x, "prompt_strict_wilson_low") for x in rows]
        high = [number(x, "prompt_strict_wilson_high") for x in rows]
        ax.errorbar(K_LEVELS, y, yerr=[[a - b for a, b in zip(y, low)], [b - a for a, b in zip(y, high)]],
                    fmt=MARKERS[m["family"]], color=COLORS[m["name"]], markersize=7, markeredgecolor="white",
                    elinewidth=1.2, capsize=0, zorder=3)
        k_axis(ax)
        clear = "clear" if r["clear"] == "yes" else "not clear"
        style(ax, f"{m['name']}\nbest: {r['best']} ({clear})")
        ax.set_xlabel("k")
        ax.set_ylim(-3, 103)
    axes[0].set_ylabel("Prompts fully passed (%)")
    axes[-1].legend(frameon=False, fontsize=8, loc="upper right")
    fig.suptitle("Small models drop steadily, bigger ones fall like a cliff. Solid black = best-fit shape, "
                 "gray band = knee (k = 2 to 3)", x=0.06, ha="left", fontsize=12, color=TEXT, y=1.0)
    fig.tight_layout()
    save(fig, "4_shape.png")


# Part 5

# baseline vs real: for each model, the score predicted from the solo rates (gray dashed)
# and the real score (model color, with its 95% range). top row = instructions followed, bottom = prompts fully passed.
# real below the gray line = the instructions get in each other's way.

def part5_baseline():
    table = read("baseline.csv")
    models = models_by_size()
    fig, axes = plt.subplots(2, len(models), figsize=(13, 6), sharey="row")
    for col, m in enumerate(models):
        rows = [next(r for r in table if r["model"] == m["name"] and int(r["k"]) == k) for k in K_LEVELS]
        for row, (prefix, label) in enumerate([("inst", "Instructions followed (%)"), ("prompt", "Prompts fully passed (%)")]):
            ax = axes[row, col]
            ax.plot(K_LEVELS, [number(r, f"{prefix}_predicted") for r in rows], color="#808080", linewidth=1.5,
                    linestyle="--", label="predicted (solo rates)")
            model_line(ax, m, K_LEVELS, [number(r, f"{prefix}_real") for r in rows],
                       [number(r, f"{prefix}_real_low") for r in rows], [number(r, f"{prefix}_real_high") for r in rows],
                       label=False)
            # mark the k levels where the real score is clearly below the prediction
            for r in rows:
                if r[f"{prefix}_verdict"] == "interfere":
                    ax.annotate("▼", (int(r["k"]), number(r, f"{prefix}_real")), xytext=(0, -12),
                                textcoords="offset points", ha="center", fontsize=7, color=TEXT_2)
            k_axis(ax)
            style(ax, m["name"] if row == 0 else None)
            if col == 0:
                ax.set_ylabel(label)
            if row == 1:
                ax.set_xlabel("k")
        axes[0, col].set_ylim(55, 100)
        axes[1, col].set_ylim(-12, 103)
    axes[0, 0].legend(frameon=False, fontsize=8, loc="lower left")
    fig.suptitle("Instructions get in each other's way: from k = 5 to 8 the real score falls below the prediction "
                 "(▼ = clearly below)", x=0.06, ha="left", fontsize=12, color=TEXT)
    fig.tight_layout()
    save(fig, "5_baseline.png")


# Part 6

# type groups: 1 small chart per group. x = k, y = % followed (strict), 1 line per model.
# the first point is "solo" (the 355 prompts with k=1, ours and google's), so it has enough data.
# "combination" is left out: it is only used alone.

def part6_type_groups():
    table = read("type_groups.csv")
    models = models_by_size()
    groups = [g for g in GROUP_NAMES if any(r["group"] == g for r in table)]
    fig, axes = plt.subplots(2, 4, figsize=(13, 6.4), sharey=True)
    for ax, g in zip(axes.flat, groups):
        for m in models:
            rows = {r["k"]: r for r in table if r["model"] == m["name"] and r["group"] == g}
            ks = [k for k in K_LEVELS if (("solo" if k == 1 else str(k)) in rows)]
            y = [number(rows["solo" if k == 1 else str(k)], "rate") for k in ks]
            model_line(ax, m, ks, y, label=g == groups[0])
        k_axis(ax, ["solo"] + [str(k) for k in K_LEVELS[1:]])
        style(ax, GROUP_NAMES[g])
        ax.set_ylim(0, 105)
    # 1 legend below all the charts
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, loc="lower center", ncol=len(models), bbox_to_anchor=(0.5, -0.04))
    for ax in axes[:, 0]:
        ax.set_ylabel("Followed (%)")
    for ax in axes[1]:
        ax.set_xlabel("k")
    fig.suptitle("Length rules fall the most as k grows; keywords and punctuation hold "
                 "(language: too few in long lists to judge)", x=0.06, ha="left", fontsize=12, color=TEXT)
    fig.tight_layout()
    save(fig, "6_type_groups.png")


# Part 7

# trade-offs: a grid of groups (rows) x models (columns). each box = the drop from solo to k = 8 and 13 (points).
# red = dropped a lot, blue = held or rose, gray = no change. the rank (#1 = kept best) is in each box.

def part7_tradeoffs():
    table = read("tradeoffs.csv")
    models = models_by_size()
    # order the groups by their average drop, kept best at the top
    groups = sorted({r["group"] for r in table},
                    key=lambda g: np.mean([number(r, "drop") for r in table if r["group"] == g and r["few"] == "no"] or [0]))
    groups = [g for g in groups if g != "language"] + ["language"]
    diverging = LinearSegmentedColormap.from_list("bluered", ["#1757ac", "#84b9f3", "#efefef", "#f5a3a3", "#c72a2b"])
    grid = [[number(next(r for r in table if r["model"] == m["name"] and r["group"] == g), "drop") for m in models]
            for g in groups]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    # groups with too few instructions are drawn gray, so they do not look like a finding
    masked = np.ma.masked_array(grid, mask=[[next(r for r in table if r["model"] == m["name"] and r["group"] == g)["few"] == "yes"
                                             for m in models] for g in groups])
    diverging.set_bad("#f5f5f5")
    image = ax.imshow(masked, cmap=diverging, vmin=-40, vmax=40, aspect="auto")
    for i, g in enumerate(groups):
        for j, m in enumerate(models):
            r = next(r for r in table if r["model"] == m["name"] and r["group"] == g)
            drop = number(r, "drop")
            rank = f"#{r['rank']}" if r["rank"] else "few"
            few = r["few"] == "yes"
            ax.text(j, i, f"{drop:+.0f}\n{rank}", ha="center", va="center", fontsize=8,
                    color=TEXT_2 if few else ("white" if abs(drop) >= 28 else TEXT))
    ax.set_xticks([x - 0.5 for x in range(1, len(models))], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, len(groups))], minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="both", length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xticks(range(len(models)), [m["name"] for m in models])
    ax.set_yticks(range(len(groups)), [GROUP_NAMES[g] for g in groups])
    bar = fig.colorbar(image, ax=ax, fraction=0.03, pad=0.02)
    bar.outline.set_visible(False)
    bar.ax.tick_params(length=0, colors=TEXT_2)
    bar.set_label("points dropped (solo -> k = 8 and 13)", color=TEXT_2)
    ax.set_title("Models keep keywords and drop length rules first (number = points dropped, #1 = kept best)",
                 loc="left", fontsize=11, color=TEXT)
    save(fig, "7_tradeoffs.png")


# Part 8

# position: for each model, % followed at the start, middle and end of the list (k = 5, 8, 13 together),
# with the 95% range. a flat line = position does not matter.

def part8_position():
    table = [r for r in read("position.csv") if r["k"] == "all"]
    models = models_by_size()
    parts = ["start", "middle", "end"]
    fig, axes = plt.subplots(1, len(models), figsize=(13, 3.4), sharey=True)
    for ax, m in zip(axes, models):
        r = next(r for r in table if r["model"] == m["name"])
        y = [number(r, p) for p in parts]
        low = [number(r, f"{p}_low") for p in parts]
        high = [number(r, f"{p}_high") for p in parts]
        ax.errorbar(range(3), y, yerr=[[a - b for a, b in zip(y, low)], [b - a for a, b in zip(y, high)]],
                    color=COLORS[m["name"]], marker=MARKERS[m["family"]], markersize=7, markeredgecolor="white",
                    linewidth=2, elinewidth=1.2, capsize=0)
        effect = "real" if r["slope_type_adjusted_real"] == "yes" else "none"
        style(ax, f"{m['name']}\nposition effect: {effect}")
        ax.set_xticks(range(3), parts)
        ax.set_xlim(-0.4, 2.4)
        ax.set_ylim(55, 100)
    axes[0].set_ylabel("Instructions followed (%)")
    fig.suptitle("No 'lost in the middle'. Only Llama 3.3 70B misses the first instructions more (k = 5, 8, 13, 95% range)",
                 x=0.06, ha="left", fontsize=12, color=TEXT, y=1.0)
    fig.tight_layout()
    save(fig, "8_position.png")


# runs the parts only when i start this file, not when another file imports it
#   python figures.py     -> all parts
#   python figures.py 1   -> only part 1 (or any list: python figures.py 2 5)
if __name__ == "__main__":
    parts = sys.argv[1:] or ["1", "2", "3", "4", "5", "6", "7", "8"]
    steps = {"1": part1_heatmap, "2": part2_size_curves, "3": part3_capacity, "4": part4_shape,
             "5": part5_baseline, "6": part6_type_groups, "7": part7_tradeoffs, "8": part8_position}
    for part in parts:
        steps[part]()
