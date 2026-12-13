# Task 014
# 7 Parts = 1. Main table: for each model and k, % of instructions followed and % of prompts fully passed, with error ranges.
# 2. Capacity k*: the k where a model drops below 50% of prompts fully passed.
# 3. Shape of the drop: is it linear, exponential or a cliff? where is the knee?
# 4. Baseline: multiply the single pass rates to predict the score at k, then compare with the real score.
# 5. Type groups and trade-offs: which kinds of instructions fail first, and which survive to k=13.
# 6. Position: are instructions at the start, middle or end of the list missed more (k=5 and up)?
# 7. Family: does the score go up with size inside gemma (4B, 12B, 27B) and llama (8B, 70B)?

# reads scores/per_instruction.jsonl (made by score.py). no model calls, free.
# each part saves 1 csv in results/, and its result is written at the end of this file.
# uses only our 300 prompts (source = pilot): google's prompts have only k = 1 to 3 (they were for check.py).

import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
import statsmodels.api as sm
from scipy.optimize import minimize
from statsmodels.stats.proportion import proportion_confint

from config import K_LEVELS, MODELS, RESULTS_DIR, SCORES_DIR


# Helpers: load the rows

def load_rows():
    # all score rows of our 300 prompts
    rows = []
    with open(Path(SCORES_DIR) / "per_instruction.jsonl", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["source"] == "pilot":
                rows.append(r)
    return rows


# Helpers: error ranges

def wilson(passed, total):
    # 95% range for a %, for example 40 of 50 passed -> 80%, range 67% to 89%
    low, high = proportion_confint(passed, total, alpha=0.05, method="wilson")
    return 100 * low, 100 * high


def clustered(values, groups):
    # 95% range for a % of instructions, fair for instructions in the same prompt
    # (if a model fails a prompt, it often fails several instructions in it, so they are not independent)
    # values = 1 (pass) or 0 (fail), one per instruction. groups = the prompt each instruction is in.
    mean = sum(values) / len(values)
    # all values the same (all pass or all fail): no spread, the range is just the value
    if len(set(values)) == 1:
        return 100 * mean, 100 * mean
    # the % as a regression with only an intercept, so we can use statsmodels' clustered error
    # groups as numbers 0, 1, 2 ... (statsmodels needs numbers, and a prompt can be named like "8-12")
    groups = np.unique([str(g) for g in groups], return_inverse=True)[1]
    fit = sm.OLS(values, [1] * len(values)).fit(cov_type="cluster", cov_kwds={"groups": groups})
    se = fit.bse[0]
    # mean +- 1.96 errors, kept inside 0 to 100
    return 100 * max(0, mean - 1.96 * se), 100 * min(1, mean + 1.96 * se)


# Part 1

def part1_main_table(rows):
    # 1 line per model, k and answer set:
    #   answers = "all": every answer (a cut-off answer counts as a fail)
    #   answers = "ok_only": cut-off answers left out (to see the effect of the 4096 token limit)
    table = []
    for model in MODELS:
        for k in K_LEVELS:
            cell = [r for r in rows if r["model"] == model["name"] and r["k"] == k]
            # skip models with no answers (switched off)
            if not cell:
                continue
            for answers in ["all", "ok_only"]:
                picked = cell if answers == "all" else [r for r in cell if r["label"] == "ok"]
                table.append(cell_line(model, k, answers, picked, cell))
    return table


def cell_line(model, k, answers, picked, cell):
    # all the numbers for 1 model, 1 k, 1 answer set
    line = {"model": model["name"], "size": model["size"], "family": model["family"], "k": k, "answers": answers}

    # prompts: group the instruction rows by prompt
    prompts = defaultdict(list)
    for r in picked:
        prompts[r["key"]].append(r)
    line["prompts"] = len(prompts)
    # how many prompts of this cell were cut off (the same in both answer sets, as a note)
    line["cut_off"] = len({r["key"] for r in cell if r["label"] == "cut_off"})
    line["instructions"] = len(picked)

    for check in ["strict", "loose"]:
        # instruction level: % of instructions followed
        values = [int(r[check]) for r in picked]
        groups = [r["key"] for r in picked]
        passed = sum(values)
        line[f"inst_{check}"] = 100 * passed / len(values)
        line[f"inst_{check}_wilson_low"], line[f"inst_{check}_wilson_high"] = wilson(passed, len(values))
        line[f"inst_{check}_cluster_low"], line[f"inst_{check}_cluster_high"] = clustered(values, groups)

        # prompt level: % of prompts with every instruction followed
        full = sum(all(r[check] for r in p) for p in prompts.values())
        line[f"prompt_{check}"] = 100 * full / len(prompts)
        line[f"prompt_{check}_wilson_low"], line[f"prompt_{check}_wilson_high"] = wilson(full, len(prompts))

    # round all % to 1 decimal
    return {key: round(v, 1) if isinstance(v, float) else v for key, v in line.items()}


# Part 2

# k* = the number of instructions where a model drops below 50% of prompts fully passed (tau = 0.5).
# 2 ways, so they can check each other:
#   fit: an s-curve through all 300 prompts, k* = where the curve crosses 50%
#   simple: a straight line between the 2 k levels around 50% (on a log k scale)
# error range for the fit: bootstrap (pick the 50 prompts of each k again at random, 1000 times, fit again).

TAU = 0.5
BOOTSTRAP = 1000


def prompt_results(rows, model, check):
    # 1 pair per prompt: (k, 1 if every instruction passed else 0)
    prompts = defaultdict(list)
    for r in rows:
        if r["model"] == model:
            prompts[r["key"]].append(r)
    return [(p[0]["k"], int(all(r[check] for r in p))) for p in prompts.values()]


def fit_curve(results):
    # s-curve: chance of full pass = 1 / (1 + (k / k*) ^ slope)
    # at k = k* the chance is exactly 50%, so the fit gives k* directly.
    # (2 numbers only, k* and slope: with 6 k levels a bigger curve would just follow the noise)
    k = np.array([x[0] for x in results], dtype=float)
    passed = np.array([x[1] for x in results], dtype=float)

    def badness(params):
        # how badly the curve fits the 0/1 results (negative log likelihood, smaller = better)
        log_k_star, slope = params
        chance = 1 / (1 + np.exp(slope * (np.log(k) - log_k_star)))
        chance = np.clip(chance, 1e-9, 1 - 1e-9)
        return -np.sum(passed * np.log(chance) + (1 - passed) * np.log(1 - chance))

    # start at k* = 4, slope = 2, then move until the fit is best
    best = minimize(badness, x0=[math.log(4), 2], method="Nelder-Mead")
    return math.exp(best.x[0]), best.x[1]


def simple_k_star(results):
    # the first k below 50%, and a straight line (in log k) from the k before it
    rate = {k: np.mean([p for kk, p in results if kk == k]) for k in K_LEVELS}
    for before, after in zip(K_LEVELS, K_LEVELS[1:]):
        if rate[before] >= TAU > rate[after]:
            share = (rate[before] - TAU) / (rate[before] - rate[after])
            return math.exp(math.log(before) + share * (math.log(after) - math.log(before)))
    # below 50% already at k=1 -> None as "< 1". never below 50% -> None as "> 13"
    return None


def part2_capacity(rows):
    rng = np.random.default_rng(0)
    table = []
    for model in MODELS:
        if not any(r["model"] == model["name"] for r in rows):
            continue
        for check in ["strict", "loose"]:
            results = prompt_results(rows, model["name"], check)
            k_star, slope = fit_curve(results)

            # bootstrap: same number of prompts for each k, picked again with repeats
            by_k = {k: [x for x in results if x[0] == k] for k in K_LEVELS}
            boot = []
            for _ in range(BOOTSTRAP):
                again = [by_k[k][i] for k in K_LEVELS for i in rng.integers(0, len(by_k[k]), len(by_k[k]))]
                boot.append(fit_curve(again)[0])
            low, high = np.percentile(boot, [2.5, 97.5])

            simple = simple_k_star(results)
            table.append({
                "model": model["name"], "size": model["size"], "family": model["family"], "check": check,
                "k_star": round(k_star, 2), "k_star_low": round(low, 2), "k_star_high": round(high, 2),
                "slope": round(slope, 2),
                "k_star_simple": round(simple, 2) if simple else "",
            })
    return table


def print_part2(table):
    print(f"\n{'Model':15} {'check':7} {'k* (fit)':>8} {'95% range':>13} {'k* (simple)':>12} {'slope':>6}")
    for t in table:
        print(f"{t['model']:15} {t['check']:7} {t['k_star']:8.2f} {t['k_star_low']:6.2f}-{t['k_star_high']:<6.2f} "
              f"{str(t['k_star_simple']):>12} {t['slope']:6.2f}")


# Part 3

# shape of the drop: which of 3 shapes fits the scores over k best?
#   linear:      the score drops by the same amount for each instruction added    (score = a - b*k)
#   exponential: the score drops by the same share for each instruction added     (score = a * e^(-b*k))
#   cliff:       the score stays high, then falls fast around 1 point, then flattens (the s-curve of part 2)
# each shape has 2 numbers, so the fits are fair to compare. best = lowest AIC (a fit score, smaller = better).
# AIC gap to the next best: 2 or more = the best shape is clearly better, less = not clear.
# done for both scores: prompts fully passed, and instructions followed (strict).
# knee: the step between 2 k levels where the score falls the most per added instruction (from the real scores).

SHAPES = {
    "linear": (lambda k, a, b: a - b * k, [1.0, 0.05]),
    "exponential": (lambda k, a, b: a * np.exp(-b * k), [1.0, 0.2]),
    "cliff": (lambda k, a, b: 1 / (1 + np.exp(b * (np.log(k) - a))), [math.log(4), 2.0]),
}


def fit_shape(shape, results):
    # results = (k, 1 or 0) pairs. returns the AIC of the best fit of this shape, and its 2 numbers (a, b)
    # (the 2 numbers are saved, so figures.py can draw the curve)
    formula, start = SHAPES[shape]
    k = np.array([x[0] for x in results], dtype=float)
    passed = np.array([x[1] for x in results], dtype=float)

    def badness(params):
        # the same "how badly does it fit" as part 2. scores outside 0-100% are cut to fit.
        chance = np.clip(formula(k, *params), 1e-9, 1 - 1e-9)
        return -np.sum(passed * np.log(chance) + (1 - passed) * np.log(1 - chance))

    best = minimize(badness, x0=start, method="Nelder-Mead")
    # AIC = 2 x (number of fitted numbers) + 2 x badness
    return 2 * 2 + 2 * best.fun, best.x


def knee(results):
    # the biggest fall per added instruction between 2 neighbouring k levels, for example "2->3: -30 points per instruction"
    rate = {k: 100 * np.mean([p for kk, p in results if kk == k]) for k in K_LEVELS}
    steps = [((rate[before] - rate[after]) / (after - before), before, after) for before, after in zip(K_LEVELS, K_LEVELS[1:])]
    fall, before, after = max(steps)
    return f"{before}->{after}", round(fall, 1)


def part3_shape(rows):
    table = []
    for model in MODELS:
        if not any(r["model"] == model["name"] for r in rows):
            continue
        for score in ["prompts", "instructions"]:
            if score == "prompts":
                results = prompt_results(rows, model["name"], "strict")
            else:
                results = [(r["k"], int(r["strict"])) for r in rows if r["model"] == model["name"]]
            fits = {shape: fit_shape(shape, results) for shape in SHAPES}
            aic = {shape: fits[shape][0] for shape in SHAPES}
            ranked = sorted(aic, key=aic.get)
            gap = aic[ranked[1]] - aic[ranked[0]]
            step, fall = knee(results)
            table.append({
                "model": model["name"], "size": model["size"], "family": model["family"], "score": score,
                "aic_linear": round(aic["linear"], 1), "aic_exponential": round(aic["exponential"], 1),
                "aic_cliff": round(aic["cliff"], 1),
                "best": ranked[0], "second": ranked[1], "gap": round(gap, 1),
                "clear": "yes" if gap >= 2 else "no",
                "knee": step, "knee_fall_per_instruction": fall,
                # the 2 numbers of each shape (for drawing the curves)
                **{f"{shape}_{name}": round(float(fits[shape][1][i]), 4) for shape in SHAPES for i, name in enumerate("ab")},
            })
    return table


def print_part3(table):
    print(f"\n{'Model':15} {'score':13} {'linear':>8} {'expon.':>8} {'cliff':>8}  {'best':12} {'gap':>5} clear  knee (fall per instr.)")
    for t in table:
        print(f"{t['model']:15} {t['score']:13} {t['aic_linear']:8.1f} {t['aic_exponential']:8.1f} {t['aic_cliff']:8.1f}  "
              f"{t['best']:12} {t['gap']:5.1f} {t['clear']:5}  {t['knee']} ({t['knee_fall_per_instruction']})")


# Part 4

# independence baseline: if instructions did not affect each other, what would the score be?
# 1. solo rate: how often each model follows each instruction type when it is the only one (k=1).
#    uses all 355 prompts with k=1: our 50 and google's 305, so every type has at least 7.
# 2. predicted score at k, from the solo rates of the instructions in each prompt:
#      instructions followed = the average solo rate of the instructions
#      prompts fully passed  = solo rate x solo rate x ... (all instructions of the prompt), then the average
#    (for example solo rates 0.9 and 0.8 -> both pass 0.9 x 0.8 = 0.72 of the time)
# 3. compare with the real score and its 95% range:
#      real below the range of the prediction -> "interfere" (instructions get in each other's way)
#      real above                             -> "help"
#      inside                                 -> "no clear difference"
# the predicted instructions-followed score also shows if a k level holds easier or harder types.


def load_solo_rows():
    # all score rows with k=1, from both sources (ours and google's)
    rows = []
    with open(Path(SCORES_DIR) / "per_instruction.jsonl", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["k"] == 1:
                rows.append(r)
    return rows


def solo_rates(solo_rows, model):
    # {instruction type: share followed when alone}, for example {"keywords:existence": 0.92, ...}
    by_type = defaultdict(list)
    for r in solo_rows:
        if r["model"] == model:
            by_type[r["instruction"]].append(int(r["strict"]))
    return {name: sum(v) / len(v) for name, v in by_type.items()}


def part4_baseline(rows, solo_rows):
    table = []
    for model in MODELS:
        if not any(r["model"] == model["name"] for r in rows):
            continue
        solo = solo_rates(solo_rows, model["name"])
        for k in K_LEVELS:
            cell = [r for r in rows if r["model"] == model["name"] and r["k"] == k]
            prompts = defaultdict(list)
            for r in cell:
                prompts[r["key"]].append(r)

            # instructions followed: predicted vs real
            inst_pred = 100 * np.mean([solo[r["instruction"]] for r in cell])
            values = [int(r["strict"]) for r in cell]
            inst_real = 100 * np.mean(values)
            inst_low, inst_high = clustered(values, [r["key"] for r in cell])

            # prompts fully passed: predicted (product of solo rates) vs real
            prompt_pred = 100 * np.mean([np.prod([solo[r["instruction"]] for r in p]) for p in prompts.values()])
            full = sum(all(r["strict"] for r in p) for p in prompts.values())
            prompt_real = 100 * full / len(prompts)
            prompt_low, prompt_high = wilson(full, len(prompts))

            table.append({
                "model": model["name"], "size": model["size"], "family": model["family"], "k": k,
                "inst_predicted": round(inst_pred, 1), "inst_real": round(inst_real, 1),
                "inst_real_low": round(inst_low, 1), "inst_real_high": round(inst_high, 1),
                "inst_verdict": verdict(inst_pred, inst_low, inst_high),
                "prompt_predicted": round(prompt_pred, 1), "prompt_real": round(prompt_real, 1),
                "prompt_real_low": round(prompt_low, 1), "prompt_real_high": round(prompt_high, 1),
                "prompt_verdict": verdict(prompt_pred, prompt_low, prompt_high),
            })
    return table


def verdict(predicted, low, high):
    # where the prediction sits against the 95% range of the real score
    if predicted > high:
        return "interfere"
    if predicted < low:
        return "help"
    return "no clear difference"


def print_part4(table):
    for model in MODELS:
        lines = [t for t in table if t["model"] == model["name"]]
        if not lines:
            continue
        print(f"\n{model['name']}")
        print(f"  {'k':>3}  {'instructions: predicted / real':36}  prompts fully passed: predicted / real")
        for t in lines:
            inst = f"{t['inst_predicted']:5.1f} / {t['inst_real']:5.1f}  {t['inst_verdict']}"
            prompt = f"{t['prompt_predicted']:5.1f} / {t['prompt_real']:5.1f}  {t['prompt_verdict']}"
            print(f"  {t['k']:>3}  {inst:36}  {prompt}")


# Part 5

# type groups: google's 9 groups = the part of the instruction name before the colon
#   (for example "keywords:existence" -> keywords). groups, not the 25 single types, so each has enough data.
# a. the pass rate (strict) of each group at each k, and "solo" = alone (the 355 k=1 prompts, as in part 4).
# b. trade-offs: how much each group drops from solo to high k (k=8 and 13 together, for more data).
#    rank 1 = drops the least (the model keeps it). is the ranking the same for every model?
# 2 groups are special: "combination" is only used alone (k=1), so it has no trade-off.
#   "language" clashes with many types, so it is rare in long lists (marked "few" when under 20 instructions).

HIGH_K = [8, 13]
FEW = 20


def group(instruction):
    # "keywords:existence" -> "keywords"
    return instruction.split(":")[0]


def part5_type_groups(rows, solo_rows):
    # a. one line per model, group and k (k = "solo" for the 355 alone prompts)
    groups_table = []
    # b. one line per model and group
    trade_table = []
    for model in MODELS:
        mine = [r for r in rows if r["model"] == model["name"]]
        if not mine:
            continue
        solo_mine = [r for r in solo_rows if r["model"] == model["name"]]
        names = sorted({group(r["instruction"]) for r in solo_mine})
        for name in names:
            solo = [int(r["strict"]) for r in solo_mine if group(r["instruction"]) == name]
            for k in ["solo"] + K_LEVELS:
                picked = solo if k == "solo" else [int(r["strict"]) for r in mine if r["k"] == k and group(r["instruction"]) == name]
                if not picked:
                    continue
                low, high = wilson(sum(picked), len(picked))
                groups_table.append({
                    "model": model["name"], "size": model["size"], "family": model["family"], "group": name, "k": k,
                    "instructions": len(picked), "rate": round(100 * np.mean(picked), 1),
                    "low": round(low, 1), "high": round(high, 1),
                })

            # trade-off: solo rate vs high k rate
            high_k = [int(r["strict"]) for r in mine if r["k"] in HIGH_K and group(r["instruction"]) == name]
            if not high_k:
                continue
            solo_rate, high_rate = 100 * np.mean(solo), 100 * np.mean(high_k)
            trade_table.append({
                "model": model["name"], "size": model["size"], "family": model["family"], "group": name,
                "solo_rate": round(solo_rate, 1), "high_k_rate": round(high_rate, 1),
                "drop": round(solo_rate - high_rate, 1), "high_k_instructions": len(high_k),
                "few": "yes" if len(high_k) < FEW else "no",
            })

    # rank the groups inside each model: 1 = smallest drop (kept best)
    # groups marked "few" get no rank: with so little data their drop is mostly noise
    for model in {t["model"] for t in trade_table}:
        lines = sorted([t for t in trade_table if t["model"] == model and t["few"] == "no"], key=lambda t: t["drop"])
        for i, t in enumerate(lines, 1):
            t["rank"] = i
        for t in trade_table:
            if t["model"] == model and t["few"] == "yes":
                t["rank"] = ""
    return groups_table, trade_table


def same_order(trade_table):
    # do the models rank the groups the same way? average spearman correlation over every pair of models
    # (1 = the same order, 0 = no relation, -1 = the opposite order). groups marked "few" are left out.
    from itertools import combinations
    from scipy.stats import spearmanr
    models = sorted({t["model"] for t in trade_table})
    names = sorted({t["group"] for t in trade_table if t["few"] == "no"})
    drop = {(t["model"], t["group"]): t["drop"] for t in trade_table}
    pairs = [spearmanr([drop[(a, g)] for g in names], [drop[(b, g)] for g in names])[0] for a, b in combinations(models, 2)]
    return round(float(np.mean(pairs)), 2), names


def print_part5(trade_table):
    models = [m["name"] for m in MODELS if any(t["model"] == m["name"] for t in trade_table)]
    names = sorted({t["group"] for t in trade_table})
    line = {(t["model"], t["group"]): t for t in trade_table}
    print("\ntrade-offs: drop from solo to k=8+13 (points), rank 1 = kept best")
    print(f"{'group':20}" + "".join(f"{m:>16}" for m in models))
    for name in names:
        cells = ""
        for m in models:
            t = line.get((m, name))
            rank = f"(#{t['rank']})" if t and t["rank"] else "(-) "
            cells += f"{t['drop']:9.1f} {rank}{'*' if t['few'] == 'yes' else ' '}" if t else f"{'-':>16}"
        print(f"{name:20}{cells}")
    rho, used = same_order(trade_table)
    print(f"* = fewer than {FEW} instructions at k=8+13. same order across models (spearman, {len(used)} groups): {rho}")


# Part 6

# position: are instructions at the start, middle or end of the list missed more often? ("lost in the middle")
# only k = 5, 8, 13: with 1 to 3 instructions there is no real middle.
# position in the list from 0 (first) to 1 (last) = (place - 1) / (k - 1), for example 3rd of 5 -> 0.5
#   start = the first third (0 to under 0.34), middle = 0.34 to 0.66, end = the last third (over 0.66)
# a. pass rate (strict) at start, middle and end, with the clustered range (instructions in 1 prompt are not independent)
# b. slope: points gained or lost from the first to the last place (a straight line through all instructions).
#    its range does not include 0 -> a real position effect.
# c. the same slope after removing the type effect: compose.py skips types that clash with ones already picked,
#    so types that clash a lot land early more often. "type-adjusted" compares each instruction with the average
#    of its own type for that model, so only the position is left.
POSITION_K = [5, 8, 13]


def place(r):
    # 0 = first, 1 = last
    return (r["position"] - 1) / (r["k"] - 1)


def part_of_list(x):
    if x < 0.34:
        return "start"
    if x <= 0.66:
        return "middle"
    return "end"


def slope(values, places, groups):
    # straight line: pass = a + b x place. b = the change from first to last place. clustered by prompt.
    X = sm.add_constant(np.array(places))
    groups = np.unique([str(g) for g in groups], return_inverse=True)[1]
    fit = sm.OLS(np.array(values, dtype=float), X).fit(cov_type="cluster", cov_kwds={"groups": groups})
    b, se = fit.params[1], fit.bse[1]
    return 100 * b, 100 * (b - 1.96 * se), 100 * (b + 1.96 * se)


def part6_position(rows):
    table = []
    for model in MODELS:
        mine = [r for r in rows if r["model"] == model["name"] and r["k"] in POSITION_K]
        if not mine:
            continue
        # the average of each type for this model (for the type-adjusted slope)
        by_type = defaultdict(list)
        for r in mine:
            by_type[r["instruction"]].append(int(r["strict"]))
        type_mean = {name: np.mean(v) for name, v in by_type.items()}

        for k in POSITION_K + ["all"]:
            cell = mine if k == "all" else [r for r in mine if r["k"] == k]
            line = {"model": model["name"], "size": model["size"], "family": model["family"], "k": k}
            # a. start, middle, end
            for part in ["start", "middle", "end"]:
                picked = [r for r in cell if part_of_list(place(r)) == part]
                values = [int(r["strict"]) for r in picked]
                low, high = clustered(values, [f"{r['k']}-{r['key']}" for r in picked])
                line[part] = round(100 * np.mean(values), 1)
                line[f"{part}_low"], line[f"{part}_high"] = round(low, 1), round(high, 1)
                line[f"{part}_instructions"] = len(values)
            # b. raw slope, c. type-adjusted slope
            places = [place(r) for r in cell]
            groups = [f"{r['k']}-{r['key']}" for r in cell]
            raw = slope([int(r["strict"]) for r in cell], places, groups)
            adjusted = slope([int(r["strict"]) - type_mean[r["instruction"]] for r in cell], places, groups)
            for name, (b, low, high) in [("slope", raw), ("slope_type_adjusted", adjusted)]:
                line[name], line[f"{name}_low"], line[f"{name}_high"] = round(b, 1), round(low, 1), round(high, 1)
                line[f"{name}_real"] = "yes" if low > 0 or high < 0 else "no"
            table.append(line)
    return table


def print_part6(table):
    print(f"\n{'Model':15} {'k':>4} {'start':>6} {'middle':>7} {'end':>6}   {'slope first->last (range)':28} {'type-adjusted (range)':26}")
    for t in table:
        raw = f"{t['slope']:+6.1f} ({t['slope_low']:+.1f} to {t['slope_high']:+.1f}) {'*' if t['slope_real'] == 'yes' else ''}"
        adj = f"{t['slope_type_adjusted']:+6.1f} ({t['slope_type_adjusted_low']:+.1f} to {t['slope_type_adjusted_high']:+.1f}) {'*' if t['slope_type_adjusted_real'] == 'yes' else ''}"
        print(f"{t['model']:15} {str(t['k']):>4} {t['start']:6.1f} {t['middle']:7.1f} {t['end']:6.1f}   {raw:28} {adj:26}")
    print("* = the range does not include 0: a real position effect")


# Part 7

# family: inside one family, does the bigger model follow more instructions?
# steps: gemma 4B -> 12B, 12B -> 27B, 4B -> 27B, and llama 8B -> 70B.
# both models answered the same prompts, so we compare them prompt by prompt (paired), which is fairer:
#   instructions: bigger - smaller for each instruction (+1, 0 or -1), averaged, range clustered by prompt
#   prompts:      bigger - smaller for each prompt (fully passed or not), averaged
# for each k, and for all k together. range does not include 0 -> a real gain (or loss).
STEPS = [("gemma", "Gemma 3 4B", "Gemma 3 12B"), ("gemma", "Gemma 3 12B", "Gemma 3 27B"),
         ("gemma", "Gemma 3 4B", "Gemma 3 27B"), ("llama", "Llama 3.1 8B", "Llama 3.3 70B")]


def mean_range(values, groups):
    # average of the differences, with a 95% range clustered by group (in points)
    groups = np.unique([str(g) for g in groups], return_inverse=True)[1]
    fit = sm.OLS(np.array(values, dtype=float), np.ones(len(values))).fit(cov_type="cluster", cov_kwds={"groups": groups})
    b, se = fit.params[0], fit.bse[0]
    return 100 * b, 100 * (b - 1.96 * se), 100 * (b + 1.96 * se)


def part7_family(rows):
    # each instruction by (model, prompt, place), so the 2 models line up
    result = {(r["model"], r["key"], r["position"]): int(r["strict"]) for r in rows}
    k_of = {r["key"]: r["k"] for r in rows}
    table = []
    for family, small, big in STEPS:
        if not any(r["model"] == small for r in rows) or not any(r["model"] == big for r in rows):
            continue
        for k in K_LEVELS + ["all"]:
            keys = sorted({key for key, kk in k_of.items() if k == "all" or kk == k})
            # instructions: 1 difference per instruction
            inst = [(result[(big, key, pos)] - result[(small, key, pos)], key)
                    for key in keys for pos in range(1, k_of[key] + 1)]
            i_mean, i_low, i_high = mean_range([d for d, _ in inst], [g for _, g in inst])
            # prompts: 1 difference per prompt (fully passed = every instruction passed)
            full = lambda model, key: int(all(result[(model, key, pos)] for pos in range(1, k_of[key] + 1)))
            prom = [full(big, key) - full(small, key) for key in keys]
            p_mean, p_low, p_high = mean_range(prom, keys)
            table.append({
                "family": family, "smaller": small, "bigger": big, "k": k,
                "inst_gain": round(i_mean, 1), "inst_low": round(i_low, 1), "inst_high": round(i_high, 1),
                "inst_real": "yes" if i_low > 0 or i_high < 0 else "no",
                "prompt_gain": round(p_mean, 1), "prompt_low": round(p_low, 1), "prompt_high": round(p_high, 1),
                "prompt_real": "yes" if p_low > 0 or p_high < 0 else "no",
            })
    return table


def print_part7(table):
    print(f"\n{'step':28} {'k':>4}   {'instructions gain (range)':28} {'prompts gain (range)':28}")
    for t in table:
        inst = f"{t['inst_gain']:+5.1f} ({t['inst_low']:+.1f} to {t['inst_high']:+.1f}) {'*' if t['inst_real'] == 'yes' else ''}"
        prom = f"{t['prompt_gain']:+5.1f} ({t['prompt_low']:+.1f} to {t['prompt_high']:+.1f}) {'*' if t['prompt_real'] == 'yes' else ''}"
        print(f"{t['smaller'] + ' -> ' + t['bigger'].split()[-1]:28} {str(t['k']):>4}   {inst:28} {prom:28}")
    print("gain = bigger - smaller, in points. * = the range does not include 0: a real difference")


# Helpers: save a csv and print a summary

def save(name, table):
    # 1 csv in results/, 1 line per row of the table
    Path(RESULTS_DIR).mkdir(exist_ok=True)
    file = Path(RESULTS_DIR) / name
    with open(file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(table[0]))
        writer.writeheader()
        writer.writerows(table)
    print(f"Saved {len(table)} lines to {file}")


def print_part1(table):
    # short view: all answers, strict, with the clustered range for instructions and wilson for prompts
    for model in MODELS:
        lines = [t for t in table if t["model"] == model["name"] and t["answers"] == "all"]
        if not lines:
            continue
        print(f"\n{model['name']}")
        print(f"  {'k':>3}  {'instructions followed':>24}  {'prompts fully passed':>24}  cut off")
        for t in lines:
            inst = f"{t['inst_strict']:5.1f} ({t['inst_strict_cluster_low']:.0f}-{t['inst_strict_cluster_high']:.0f})"
            prompt = f"{t['prompt_strict']:5.1f} ({t['prompt_strict_wilson_low']:.0f}-{t['prompt_strict_wilson_high']:.0f})"
            print(f"  {t['k']:>3}  {inst:>24}  {prompt:>24}  {t['cut_off']:>7}")


# runs the parts only when i start this file, not when another file imports it
#   python analyze.py       -> all parts
#   python analyze.py 3     -> only part 3 (part 2 takes about 30 seconds, so this saves time)
if __name__ == "__main__":
    import sys
    parts = sys.argv[1:] or ["1", "2", "3", "4", "5", "6", "7"]
    rows = load_rows()
    if "1" in parts:
        table = part1_main_table(rows)
        save("main_table.csv", table)
        print_part1(table)
    if "2" in parts:
        table = part2_capacity(rows)
        save("capacity.csv", table)
        print_part2(table)
    if "3" in parts:
        table = part3_shape(rows)
        save("shape.csv", table)
        print_part3(table)
    if "4" in parts:
        table = part4_baseline(rows, load_solo_rows())
        save("baseline.csv", table)
        print_part4(table)
    if "5" in parts:
        groups_table, trade_table = part5_type_groups(rows, load_solo_rows())
        save("type_groups.csv", groups_table)
        save("tradeoffs.csv", trade_table)
        print_part5(trade_table)
    if "6" in parts:
        table = part6_position(rows)
        save("position.csv", table)
        print_part6(table)
    if "7" in parts:
        table = part7_family(rows)
        save("family.csv", table)
        print_part7(table)


# Result: part 1, main table, 5 open models (all answers, strict). saved in results/main_table.csv
# % instructions followed (clustered 95% range) | % prompts fully passed (wilson 95% range)
#   k  | Llama 3.1 8B           | Llama 3.3 70B          | Gemma 3 4B             | Gemma 3 12B            | Gemma 3 27B
#   1  | 86.0 (76-96) | 86 (74-93) | 90.0 (82-98) | 90 (79-96) | 82.0 (71-93) | 82 (69-90) | 92.0 (84-100) | 92 (81-97) | 92.0 (84-100) | 92 (81-97)
#   2  | 89.0 (83-95) | 78 (65-87) | 95.0 (91-99) | 90 (79-96) | 86.0 (78-94) | 78 (65-87) | 92.0 (87-97)  | 84 (72-92) | 94.0 (90-98)  | 88 (76-94)
#   3  | 78.7 (72-85) | 48 (35-62) | 87.3 (82-93) | 66 (52-78) | 80.0 (73-87) | 52 (38-65) | 83.3 (77-89)  | 58 (44-71) | 86.7 (81-92)  | 66 (52-78)
#   5  | 78.0 (72-84) | 34 (22-48) | 87.6 (84-91) | 48 (35-62) | 87.2 (83-91) | 48 (35-62) | 89.2 (86-92)  | 50 (37-63) | 88.0 (85-91)  | 44 (31-58)
#   8  | 74.5 (71-78) |  6 (2-16)  | 86.0 (83-89) | 20 (11-33) | 79.8 (76-83) | 14 (7-26)  | 82.0 (78-86)  | 16 (8-28)  | 86.0 (83-89)  | 22 (13-35)
#  13  | 65.7 (63-68) |  0 (0-7)   | 82.0 (79-85) |  2 (0-10)  | 74.8 (72-78) |  2 (0-10)  | 79.4 (77-82)  |  2 (0-10)  | 80.9 (78-84)  |  4 (1-14)
#
# prompts fully passed, loose (k = 1, 2, 3, 5, 8, 13):
#   Llama 3.1 8B 86 82 58 44 12 0 | Llama 3.3 70B 96 92 76 58 28 10 | Gemma 3 4B 84 78 54 60 20 2
#   Gemma 3 12B 94 84 68 62 28 4  | Gemma 3 27B 94 90 68 60 38 6
# cut-off answers in our 300 prompts: Llama 8B 4, Llama 70B 7, Gemma 4B 1, Gemma 12B 1, Gemma 27B 0.
#   leaving them out changes the % of prompts fully passed by at most 1.3 points.
#
# what it shows:
# - prompts fully passed drop fast: about 82-92% at k=1, 0-4% at k=13. every model falls below 50% between k=3 and k=5.
# - instructions followed drop slowly: 82-92% at k=1, 66-82% at k=13. the 2 scores tell very different stories.
# - bigger is better at high k, in both families: k=13 instructions, llama 66 -> 82, gemma 75 -> 79 -> 81.
# - instructions followed at k=5 is higher than at k=3 for 4 of 5 models. maybe the k=5 prompts hold easier types. check in part 5.
# - loose is higher than strict, most at high k (for example llama 70B k=13: 2% strict, 10% loose).
# - with 50 prompts per k, the ranges are wide (about +-10 points at k=1).


# Result: part 2, capacity k* (tau = 0.5). saved in results/capacity.csv
# Model           check   k* (fit)     95% range  k* (simple)  slope
# Llama 3.1 8B    strict      3.01   2.63-3.43           2.92   2.25
# Llama 3.1 8B    loose       3.52   3.05-4.05           4.02   2.10
# Llama 3.3 70B   strict      4.22   3.68-4.84           4.72   2.21
# Llama 3.3 70B   loose       5.32   4.68-6.10           5.67   2.24
# Gemma 3 4B      strict      3.38   2.83-3.96           3.87   1.77
# Gemma 3 4B      loose       3.82   3.25-4.40           5.62   1.67
# Gemma 3 12B     strict      3.92   3.42-4.45            5.0   2.17
# Gemma 3 12B     loose       4.81   4.19-5.60            5.9   2.02
# Gemma 3 27B     strict      4.22   3.68-4.79           4.35   2.17
# Gemma 3 27B     loose       5.27   4.56-6.10           6.19   1.96
#
# what it shows:
# - every model can follow only about 3 to 4 instructions before it fully passes fewer than half the prompts.
# - bigger is better in both families. llama 8B -> 70B: 3.0 -> 4.2 (the ranges do not overlap, a clear gain).
#   gemma 4B -> 12B -> 27B: 3.4 -> 3.9 -> 4.2 (goes up each step, but the ranges overlap).
# - llama 70B and gemma 27B have the same k* (4.22): 2.6x the size gave no extra capacity here.
# - the gain is small: about 9x more size (8B -> 70B) adds about 1 instruction.
# - loose gives k* about 0.5 to 1 higher than strict.
# - the simple k* is close to the fit (within about 1). gemma 12B differs most: its score is exactly 50% at k=5.
# - the slope is about 2 for every model: the curves have the same shape, only k* moves.


# Result: part 3, shape of the drop (strict). saved in results/shape.csv
# AIC: smaller = better fit. gap = AIC of the second best - AIC of the best (2 or more = clear).
# Model           score           linear   expon.    cliff  best           gap clear  knee (fall per instr.)
# Llama 3.1 8B    prompts          258.4    262.3    263.8  linear         3.9 yes    2->3 (30.0)
# Llama 3.1 8B    instructions    1826.5   1826.4   1827.1  exponential    0.1 no     2->3 (10.3)
# Llama 3.3 70B   prompts          276.7    274.1    271.5  cliff          2.7 yes    2->3 (24.0)
# Llama 3.3 70B   instructions    1318.3   1318.2   1318.4  exponential    0.0 no     2->3 (7.7)
# Gemma 3 4B      prompts          307.4    301.3    305.4  exponential    4.0 yes    2->3 (26.0)
# Gemma 3 4B      instructions    1617.8   1618.0   1621.0  linear         0.2 no     2->3 (6.0)
# Gemma 3 12B     prompts          285.2    275.0    275.0  cliff          0.1 no     2->3 (26.0)
# Gemma 3 12B     instructions    1439.4   1439.3   1439.1  cliff          0.2 no     2->3 (8.7)
# Gemma 3 27B     prompts          286.0    276.9    274.7  cliff          2.2 yes    2->3 (22.0)
# Gemma 3 27B     instructions    1339.1   1339.1   1339.4  exponential    0.0 no     2->3 (7.3)
#
# what it shows:
# - prompts fully passed: the shape changes with size. small models drop steadily from the start
#   (llama 8B linear, gemma 4B exponential). the bigger models stay high first and then fall (cliff:
#   llama 70B, gemma 27B, and gemma 12B where cliff and exponential tie).
# - instructions followed: the 3 shapes fit equally well (gap 0.2 or less). the drop is slow and steady,
#   with no clear shape.
# - the knee is the same for every model: k=2 -> 3. there the % of prompts fully passed falls 22 to 30 points
#   for 1 added instruction, the biggest fall per instruction anywhere in the curve.
# - careful: 6 k levels and 50 prompts per k. the "clear" gaps are only 2 to 4, so the shape result is a hint, not proof.


# Result: part 4, independence baseline (strict). saved in results/baseline.csv
# predicted = from the solo rates (k=1, 355 prompts) / real = the real score. verdict uses the 95% range of the real score.
#          instructions followed: predicted / real            prompts fully passed: predicted / real
#  k | Llama 8B     | Llama 70B    | Gemma 4B     | Gemma 12B    | Gemma 27B    || Llama 8B   | Llama 70B  | Gemma 4B   | Gemma 12B  | Gemma 27B
#  1 | 81.1 / 86.0  | 90.5 / 90.0  | 78.6 / 82.0  | 84.7 / 92.0  | 83.6 / 92.0 h|| 81.1 / 86  | 90.5 / 90  | 78.6 / 82  | 84.7 / 92  | 83.6 / 92
#  2 | 86.8 / 89.0  | 94.7 / 95.0  | 84.4 / 86.0  | 88.6 / 92.0  | 89.2 / 94.0 h|| 75.3 / 78  | 89.6 / 90  | 71.8 / 78  | 78.7 / 84  | 79.7 / 88
#  3 | 83.4 / 78.7  | 91.9 / 87.3  | 82.7 / 80.0  | 86.8 / 83.3  | 86.1 / 86.7  || 57.2 / 48  | 77.3 / 66  | 55.0 / 52  | 65.1 / 58  | 63.7 / 66
#  5 | 85.4 / 78.0 i| 94.0 / 87.6 i| 84.1 / 87.2  | 87.1 / 89.2  | 88.1 / 88.0  || 45.2 / 34  | 71.8 / 48 i| 40.5 / 48  | 48.7 / 50  | 52.1 / 44
#  8 | 82.9 / 74.5 i| 92.3 / 86.0 i| 83.3 / 79.8  | 87.6 / 82.0 i| 87.5 / 86.0  || 20.8 /  6 i| 49.5 / 20 i| 20.6 / 14  | 32.3 / 16 i| 32.4 / 22
# 13 | 82.7 / 65.7 i| 91.7 / 82.0 i| 83.6 / 74.8 i| 87.1 / 79.4 i| 87.3 / 80.9 i||  6.8 /  0  | 27.8 /  2 i|  7.7 /  2  | 13.2 /  2 i| 13.6 /  4 i
# i = interfere (real below the range), h = help (real above), no mark = no clear difference
#
# what it shows:
# - instructions get in each other's way, and more so as k grows. at k=1 to 3 the real scores match the prediction.
#   from k=5 or 8 they fall below it. at k=13 every model follows 6 to 17 points fewer instructions than its solo rates predict.
# - so the drop is not only "more chances to fail": each instruction also gets harder when many others are in the list.
# - llama 70B interferes the most for prompts fully passed: predicted 28% at k=13, real 2%.
#   its solo rates are the highest, but they do not carry over to long lists.
# - the predicted instructions-followed score is flat over k (the type mix is about the same at every k).
#   it is 1-2 points higher at k=5 than at k=3 for every model: the k=5 prompts hold slightly easier types,
#   which explains part of the k=5 bump seen in part 1.
# - gemma 27B "help" at k=1 and 2 is not real help: the solo rates mix in google's k=1 prompts, which this model
#   found harder than ours (check.py: 88.1% google vs 90.0% ours). so the prediction is a bit low at small k.


# Result: part 5, type groups and trade-offs (strict). saved in results/type_groups.csv and results/tradeoffs.csv
# drop = solo rate - rate at k=8+13 (points). rank 1 = kept best. * = fewer than 20 instructions at k=8+13 (no rank).
# group                   Llama 3.1 8B   Llama 3.3 70B      Gemma 3 4B     Gemma 3 12B     Gemma 3 27B
# change_case               7.6 (#2)      27.8 (#6)      21.2 (#6)      23.8 (#6)       9.4 (#6)
# detectable_content       26.5 (#6)       0.8 (#3)      -4.5 (#2)      -2.7 (#2)       0.0 (#3)
# detectable_format        10.9 (#4)       6.7 (#4)       8.6 (#5)      16.0 (#5)       7.5 (#5)
# keywords                 -5.0 (#1)      -2.9 (#1)      -5.7 (#1)     -15.4 (#1)      -9.8 (#1)
# language                  0.0 (-) *      0.0 (-) *    -61.1 (-) *    -50.0 (-) *    -44.4 (-) *
# length_constraints       34.7 (#7)      17.0 (#5)      28.6 (#7)      28.7 (#7)      26.3 (#7)
# punctuation               7.7 (#3)       0.0 (#2)       0.2 (#3)       0.0 (#3)       1.4 (#4)
# startend                 13.9 (#5)      34.4 (#7)       7.3 (#4)       4.3 (#4)      -1.7 (#2)
# same order across models (spearman, 7 groups): 0.61
#
# what it shows:
# - models do make trade-offs, and mostly the same ones (spearman 0.61, fairly similar order).
# - length rules are dropped first: last place for 4 of 5 models, 17 to 35 points down.
#   at k=8+13 only 43-70% of length rules are followed (words, sentences, paragraphs).
# - keywords are kept best by every model (rank 1). they even score a bit higher in long lists than alone.
#   careful: google's solo keyword prompts include harder kinds (for example letter counts), so part of this is the type mix.
# - punctuation (no commas) is kept well by every model (0 to 8 points down).
# - change of case (all capitals, all lowercase) drops a lot for 4 of 5 models (21-28 points). llama 8B is the exception.
# - start/end rules: llama 70B drops 34 points (100% -> 66%), the other models little.
# - llama 8B is the odd one: it drops content rules (placeholders, postscript) by 27 points; the others do not.
# - language is too rare in long lists to judge (it clashes with many types; only 4 at k=8+13).
#   side note: gemma follows "answer in language X" alone only 39-56% of the time (llama 100%).


# Result: part 6, position in the list (strict, k = 5, 8, 13). saved in results/position.csv
# % followed at the start / middle / end of the list. slope = points from the first to the last place (95% range).
# * = the range does not include 0 (a real position effect)
# Model              k  start  middle    end   slope first->last (range)    type-adjusted (range)
# Llama 3.1 8B     all   71.2    71.7   69.8     -0.9 (-8.9 to +7.2)          +2.2 (-4.5 to +8.9)
# Llama 3.3 70B     13   74.0    88.0   86.4    +17.7 (+8.6 to +26.7) *      +12.2 (+3.8 to +20.6) *
# Llama 3.3 70B    all   80.0    89.0   85.8     +6.3 (+0.1 to +12.4) *       +6.2 (+0.8 to +11.6) *
# Gemma 3 4B         5   91.0    88.0   83.0    -12.8 (-24.1 to -1.5) *       -6.4 (-15.5 to +2.7)
# Gemma 3 4B       all   77.4    84.0   76.8     -2.9 (-9.8 to +4.0)          -1.9 (-7.5 to +3.6)
# Gemma 3 12B        5   93.0    90.0   85.0    -12.0 (-23.3 to -0.7) *       -4.2 (-13.0 to +4.5)
# Gemma 3 12B      all   82.0    85.0   80.4     -3.6 (-10.2 to +3.1)         -0.3 (-5.6 to +4.9)
# Gemma 3 27B      all   84.2    86.7   81.8     -4.6 (-10.9 to +1.8)         -0.9 (-5.7 to +3.8)
# (every line, k = 5, 8, 13 and all, is in results/position.csv)
#
# what it shows:
# - no "lost in the middle": the middle of the list is never the worst part. it is often the best.
# - for 4 of 5 models, position does not matter once the type is taken into account (every type-adjusted range includes 0).
# - gemma 4B and 12B miss more at the end at k=5 (about -12 points), but this goes away after the type adjustment:
#   it comes from which types land at the end, not from the position.
# - llama 70B is the exception: it forgets the first instructions in long lists. at k=13 it follows 74% at the
#   start vs 88% in the middle. this stays after the type adjustment (+12 points from first to last).
# - careful: 50 prompts per k, so the ranges are wide (about +-10 points); small effects would not show.


# Result: part 7, family (strict, paired on the same prompts). saved in results/family.csv
# gain = bigger - smaller, in points (95% range). * = real difference (the range does not include 0)
# step                    k:  1        2        3        5        8        13       all
# instructions followed
# Gemma 3 4B -> 12B          +10.0*   +6.0*    +3.3     +2.0     +2.3     +4.6*    +3.8* (+2.3 to +5.2)
# Gemma 3 12B -> 27B          +0.0    +2.0     +3.3*    -1.2     +4.0*    +1.5     +1.9* (+0.6 to +3.1)
# Gemma 3 4B -> 27B          +10.0*   +8.0*    +6.7*    +0.8     +6.3*    +6.2*    +5.6* (+4.1 to +7.2)
# Llama 3.1 8B -> 70B         +4.0    +6.0*    +8.7*    +9.6*   +11.5*   +16.3*   +12.3* (+10.0 to +14.6)
# prompts fully passed
# Gemma 3 4B -> 12B          +10.0*   +6.0     +6.0     +2.0     +2.0     +0.0     +4.3* (+0.8 to +7.8)
# Gemma 3 12B -> 27B          +0.0    +4.0     +8.0*    -6.0     +6.0     +2.0     +2.3  (-1.1 to +5.7)
# Gemma 3 4B -> 27B          +10.0*  +10.0*   +14.0*    -4.0     +8.0     +2.0     +6.7* (+2.7 to +10.6)
# Llama 3.1 8B -> 70B         +4.0   +12.0*   +18.0*   +14.0    +14.0*    +2.0    +10.7* (+6.1 to +15.2)
#
# what it shows:
# - bigger is better inside both families: every "all k" instructions gain is real (llama +12.3, gemma 4B->27B +5.6).
# - llama: the gain grows with k. 8B -> 70B adds +4 points at k=1 but +16 at k=13.
#   the bigger model's lead is largest exactly where the lists are longest.
# - gemma: the gain does not grow with k. 4B -> 27B adds about +6 to +10 at most k (not at k=5, the k=5 bump).
# - gemma shows smaller returns for each step: 4B -> 12B (3x size) +3.8, 12B -> 27B (2.25x) +1.9.
# - prompts fully passed: the gain is biggest at k=2 to 3 (llama +18 at k=3) and gone at k=13,
#   where every model fails almost all prompts. size alone does not rescue long lists.
# - careful: llama has only 2 sizes, so "grows with size" is 1 step, not a trend.
