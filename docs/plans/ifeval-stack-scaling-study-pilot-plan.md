---
title: "IFEval-Stack: Instruction-Density × Model-Size Scaling Study (Pilot)"
origin: docs/brainstorms/instruction-density-scaling-study-brainstorm.md
---

# ✨ IFEval-Stack: Instruction-Density × Model-Size Scaling Study (Pilot)

## Overview

Extend the existing IFEval harness (`Instruct-Bench`) into a controlled scaling study that measures how instruction-following degrades as the **number of simultaneous constraints `k`** grows, and how that degradation **scales with model size**. The headline artifact is 2D phase diagram (model × k → fraction of instructions followed) plus a fitted **instruction-capacity scaling law `k*(N)`** — the constraint count at which a model of `N` parameters collapses below a pass-rate floor. Aimed at a publishable paper.

This plan covers the **Pilot tier** only (≈6,700 API calls, about $16, stop at $20): prove the method end-to-end and produce a draft phase diagram before committing to the Mid / Full tiers (see brainstorm: docs/brainstorms/instruction-density-scaling-study-brainstorm.md).

## Problem Statement / Motivation

Native IFEval prompts carry only 1–3 constraints, so they cannot answer "how many instructions can a model follow at once, and does that capacity grow with size?" The corrected prior report in this repo also exposed a measurement trap: Qwen returned `None` for ~40% of prompts, and naively scoring only valid responses inflated its rank. A rigorous study must (a) push `k` well beyond 3 with
*verifiable* constraints, (b) span a clean parameter ladder, and (c) separate **generation failures** from **instruction failures**.

### Novelty (must be defended — two close competitors exist)

- **ManyIFEval / "Curse of Instructions"** (Harada et al., ICLR 2025,(https://openreview.net/forum?id=R6q67CDBCH)): derives prompt-level accuracy `P(k) = p^k`, but caps at `k≤10` and **has no model-size axis** (one variant per family).
- **IFScale** (Jaroslawicz et al., 2025, (https://arxiv.org/abs/2507.11538)): sweeps keyword density 10→500 and finds three degradation patterns, but uses **frontier API models only** (no parameter ladder, opaque sizes), a **single keyword-only domain**, and derives **no capacity law**.
- **"256 LLMs"** (https://arxiv.org/abs/2510.18892): finds size does *not* cleanly correlate with IF — but uses only `k=1`, so it cannot separate per-constraint failure from multi-constraint load.

**Our open gap:** the *joint* experiment — a dense, controlled **open-weight
parameter ladder (3B→70B)** crossed with a `k`-sweep up to 30 using the **full
IFEval-atom constraint vocabulary** (not just keywords), producing `k*(N)` as a
fitted scaling law and a frontier overlay ("how many effective parameters does a
closed model behave like?"). No published work crosses both axes.

## Proposed Solution

Reuse IFEval's official, deterministic checkers unchanged. **Compose** compatible
IFEval instruction atoms into synthetic prompts with exactly `k` constraints over
fresh (non-IFEval) topics, emit them in IFEval's native JSONL schema, generate
responses across the model grid, score with `evaluation_lib`, and analyze into a
phase diagram + scaling fit.

Key insight from research: IFEval already ships the conflict graph
(`INSTRUCTION_CONFLICTS` in `instructions_registry.py`) and each instruction's
`build_description(**kwargs)` produces the exact constraint text the checker
expects. So composition = sample a compatible `k`-subset, call each atom's
`build_description`, concatenate, and record `(instruction_id_list, kwargs)`. The
official strict/loose checkers then score it with zero reimplementation.

## Technical Approach

### Architecture

New/changed modules (each small, ≤400 lines, per repo's stated style):

```
instruct_bench/
├── config.py            # CHANGED: model grid w/ size metadata + tier presets
├── instructions/
│   ├── registry.py      # NEW: wrap IFEval atoms + per-atom param samplers
│   ├── conflict.py      # NEW: load official INSTRUCTION_CONFLICTS + 2 implicit edges
│   └── compose.py       # NEW: sample compatible k-set, render prompt, emit IFEval record
├── topics.py            # NEW: bank of ≥60 fresh base writing tasks (anti-contamination)
├── build_dataset.py     # NEW: produce datasets/ifeval_stack_<tier>.jsonl (k-grid)
├── generate.py          # CHANGED: grid loop, failure taxonomy, fixed max_tokens
├── score.py             # CHANGED: per-instruction pass lists, failure-aware
├── analyze.py           # NEW: 7 parts (main table, k*, shape, baseline, type groups, position, family)
├── figures.py           # NEW: heatmap, scaling curves, capacity, serial-position
└── run_pilot.py         # NEW: orchestrates build→generate→score→analyze→figures
```

Data flow:

```
build_dataset.py → datasets/ifeval_stack_pilot.jsonl   (IFEval-schema records, k-tagged)
        ↓
generate.py → responses/<model>.jsonl  (+ meta: finish_reason, usage, failure_class)
        ↓
score.py → scores/per_instruction.jsonl  (model, k, topic, instr_id, pos, strict_pass, loose_pass, gen_failure)
        ↓
analyze.py → results/*.csv: main_table (model×k, Wilson + clustered ranges), capacity (k*), shape, baseline,
             type_groups, tradeoffs, position, family
        ↓
figures.py → figures/*.{png,pdf}  (phase-diagram heatmap, scaling curves, k* law, serial-position)
```

### Composition & Conflict Handling (how we build each prompt)

- **Clash list.** Some instructions cannot go together, for example "all lowercase" and "all uppercase". Google already has a list of these clashes (`INSTRUCTION_CONFLICTS` in `instructions_registry.py`). We use it and add 2 clashes it misses:
  - "end with this phrase" (`startend:end_checker`) and "add a P.S. at the end" (`detectable_content:postscript`)
  - "all lowercase" (`change_case:english_lowercase`) and "use sections named SECTION 1, SECTION 2" (`detectable_format:multiple_sections`)
- **Solo-only instructions.** Some instructions control the whole answer, so they cannot mix with others. We use them only at k=1:
  - `detectable_format:constrained_response` (clashes with everything)
  - `detectable_format:json_format`, `combination:two_responses`, `combination:repeat_prompt`
- **How a k-set gets picked.** Shuffle the instructions, then add them one at a time. Skip any instruction that clashes with one already picked. Also skip number settings that cannot both be true, for example "at least 300 words" with "at most 2 sentences", or the same word as "must use" and "must not use". If no valid set of size k exists, use the biggest valid size and log it. Never make a prompt that is impossible to pass. The biggest possible k is probably 12–18. We check this in Phase 1.
- **Same result every run.** Set `langdetect.DetectorFactory.seed = 0` and `random.seed(0)` before each check. Use a fixed seed when picking instructions, settings, and topics.
- **Letters only (Stage 1 lesson).** For `keywords:letter_frequency`, pick only a–z. Google's checker picks a random letter for anything else, for example `#` or `!`.
- **New topics.** `topics.py` holds 60 or more writing topics that are not from IFEval. Variety comes from different topics, not from randomness. New topics also mean the models did not see these prompts in training.
- **Check against real IFEval (k≤3).** At k=1 to 3, our new prompts must score within ±5 points of real IFEval prompts for the same models. A bigger gap means the prompt builder has a bug.

### Generation: failure taxonomy + token budget

`generate.py` records per call: `finish_reason`, `usage`, and a `failure_class` ∈
`{ok, empty_none, refusal, truncated, api_error}`:
- `empty_none` — content is None/empty (the Qwen trap).
- `truncated` — `finish_reason == "length"` (don't let a small cap fail length
  constraints artificially).
- `refusal` — heuristic refusal detection (short + apology pattern).
- **`max_tokens` is fixed at 4096 for every prompt and every model.**
  It started as `min(1024 + 256*k + 2*words_required, 4096)`. The first full run (Gemma 3 4B) cut off 15 of 841 answers, mostly IFEval k=1 prompts that ask for long documents. A fixed limit is fairer (it cannot change with k) and costs almost nothing, because only written tokens are paid. The 15 cut-off prompts were asked again with 4096.
- **Thinking is off for every model**, so all 8 models answer the same way.
- `temperature = 0`; resumable JSONL cache by `(model, prompt key)` (existing
  pattern preserved). Reasoning models (mixed into the frontier band per
  brainstorm) get a larger cap + usage-based cost logging.

### Scoring

`score.py` reuses `evaluation_lib.test_instruction_following_strict/loose`
unchanged on our generated records. Emits one row **per instruction** (not just
per prompt): `model, k, topic, instruction_id, position_index, strict_pass,
loose_pass, gen_failure`. A `gen_failure` response marks all its instructions
failed **but tagged**, so analysis can report both "IF on valid responses" and
"real-world incl. failures" (mirrors the corrected report).

### Statistics (how we read the results)

1. **Wilson interval (error range).** We test only 50 prompts, so a score like 80% is not exact. This gives a range, for example "between 67% and 89%". Tool: `statsmodels.stats.proportion.proportion_confint(method='wilson')`.
2. **Clustered SE (fair error range).** The instructions in one prompt are not independent. If a model fails a prompt, it often fails several instructions in it. This method corrects the ranges for that. Tool: `statsmodels` OLS with `cov_type='cluster'`, `groups=prompt_id` (Miller 2024, [paper](https://arxiv.org/abs/2411.00640)). Also report the normal range next to it.
3. **GLMM: moved to future work.** A bigger model of the results that tells you what matters most: model size, k, instruction type, or topic. With 5 models and 50 prompts per k its results would be uncertain, and parts 1–7 of `analyze.py` already answer each question one at a time. See Future Considerations.
4. **Scaling fit and k\*.** Draw a smooth S-shaped curve through the prompts fully passed: `chance = 1 / (1 + (k / k*)^slope)`. It has only 2 numbers, k\* and slope, so at k = k\* the chance is exactly 50% (τ = 0.5). A bigger curve with a floor and a ceiling (4 numbers) would just follow the noise with only 6 k levels. Fitted on all 300 prompts (`scipy.optimize.minimize`). Error range: bootstrap, 1,000 repeats. A simple straight-line k\* between the 2 k levels around 50% is saved too, as a check.
5. **Main score: % of instructions followed.** This score changes smoothly. A strict "all instructions passed" score can drop suddenly and mislead you (Schaeffer et al., [paper](https://arxiv.org/abs/2304.15004)). Report "all passed" as the second score. Also check the ManyIFEval idea that all-pass ≈ (single pass rate)^k.
6. **Position in the list.** Does a model forget the instructions in the middle of the list more than the ones at the start or end? (Liu et al., "lost in the middle".) Position = `(j−1)/(k−1)`, from 0 (first) to 1 (last).

**My study aims (all from the 841 prompts, no new runs):**

7. **Independence baseline (aim 1).** Get each type's pass rate when it is alone (the 355 prompts with k=1, ours and Google's). Multiply them to predict the rate at k. Compare the prediction with the real rate. Worse than the prediction = the instructions get in each other's way. Better = they help each other.
8. **Shape of the drop (aim 2).** Fit 3 shapes to each model's scores over k: linear, exponential, and cliff (the S-curve in item 4). Pick the best fit. There are only 6 k levels, so we keep it to these 3. Find where each model's knee is.
9. **Type and position (aim 3).** Pass rate for each of Google's 9 type groups (the part of the instruction ID before the colon, for example `keywords`, `length_constraints`, `detectable_format`). Groups, not the 25 single types, so each group has enough data. For position: start, middle, and end of the list, at k≥5 only.
10. **Family comparison (aim 5).** Gemma 4B→12B→27B and Llama 8B→70B. Llama has only 2 sizes, so we only say which size is better, not how the trend goes.
11. **Trade-offs (aim 6).** Rank the type groups by how well they survive from k=1 to k=13. Does a model keep some kinds of instructions and drop others, and is it the same for every model?
12. **Instruction level and prompt level (aim 7).** Report both scores (item 5), strict and loose.

### Figures

1. **Heatmap (main figure).** A colored grid. Each row is a model, from smallest to biggest. Each column is a k (1, 2, 3, 5, 8, 13). Each box shows the % of instructions that model followed at that k, as a color. It shows at a glance where models start to fail. The color turns at 50%.
2. **Size curves (open models).** The x-axis is model size, and the y-axis is the % of instructions followed. There is one line for each k. It shows if bigger models follow more instructions, and if the gain gets smaller at high k. A shaded band around each line shows the error range. The Llama models are drawn bold, because they are one family in many sizes.
3. **Capacity chart.** The x-axis is model size, and the y-axis is k\*, the number of instructions a model can follow before it breaks. One point per model, with a fitted line. This is the main result: "a model of size N can follow about k instructions."
4. **Paid models (frontier).** GPT-5.1 and Claude Sonnet 5.5 drawn on top of the open-model curve. Their sizes are not public, so they appear as a band. It shows which open-model size they act like.
5. **Position in the list.** For each size group: does the model miss the instructions at the start, the middle, or the end of the list more often?
6. **Shape of the drop.** For each model: its real scores over k, with the best-fit shape drawn through them and its knee marked.
7. **Baseline vs real.** For each model: the predicted all-passed rate (from the single pass rates) and the real one, over k.
8. **Type groups.** Pass rate of each of the 9 type groups over k, for each model.
9. **Trade-offs.** Ranking of the type groups from k=1 to k=13: which ones survive and which ones drop.

## Pilot Model Grid (exact OpenRouter IDs)

**Open-weight dense ladder (5)** — 2 *within-family* lines: Llama 3.x (8B, 70B)
and Gemma 3 (4B, 12B, 27B). A line inside one family is the best way to isolate size.

| Model | OpenRouter ID | Params (dense) | $/M in–out | Role |
|-------|---------------|----------------|------------|------|
| Llama 3.1 8B | `meta-llama/llama-3.1-8b-instruct` | 8B | 0.05–0.08 | Llama line |
| Llama 3.3 70B | `meta-llama/llama-3.3-70b-instruct` | 70B | 0.59–0.79 | Llama line |
| Gemma 3 4B | `google/gemma-3-4b-it` | 4B | 0.05–0.1 | Gemma line |
| Gemma 3 12B | `google/gemma-3-12b-it` | 12B | 0.05–0.15 | Gemma line |
| Gemma 3 27B | `google/gemma-3-27b-it` | 27B (dense) | 0.08–0.16 | Gemma line |

Llama 3.2 1B and Hermes 3 405B are no longer on OpenRouter, so Gemma 3 4B and
Gemma 3 12B replace them. The biggest open model is now 70B. Prices checked on OpenRouter before the run.

**Frontier (2, swappable)** — analyzed as a separate band:

| Model | OpenRouter ID | $/M in–out |
|-------|---------------|------------|
| GPT-5.1 | `openai/gpt-5.1` | 1.25–10 |
| Claude Sonnet 5.5 | `anthropic/claude-sonnet-5.5` | 2–10 |

Pilot grid: **8 models × k∈{1,2,3,5,8,13} × 50 prompts × 1 instantiation ≈ 2,400
calls**, plus all 541 real IFEval prompts on all 8 models for the check (4,328 calls). Total: about 6,700 calls, about $16. Claude Sonnet 5.5 replaces Claude Opus 4.8 to stay under $20.

MoE models (MoE means "Mixture of Experts". The model has many small parts, called experts, and it uses only a few of them for each word) (Qwen3-30B-A3B, Nemotron, gpt-oss) and the total-vs-active-param analysis are **deferred to Mid/Full**.

## System-Wide Impact

How the new code affects the rest of the project, and what can break:

- **Interaction.** The new files depend on each other in a chain: `build_dataset` → `generate` → `score` → `analyze`. `score` and `analyze` work with one row per instruction.
- **Errors.** Empty answers and API errors must pass through every step with their label. They must never be skipped, which was the Stage 1 bug. `score` must not crash on an empty or cut-off answer.
- **Resume.** If `generate` crashes, it continues where it stopped. So `build_dataset` must make the same prompts on every build (fixed seed).
- **Tests.** 4 checks that the pieces work together:
  1. At k=1 to 3, our new prompts score about the same as real IFEval prompts.
  2. A perfect hand-written answer passes all k checks.
  3. An empty answer gives k labeled fails, not a crash.
  4. A cut-off answer gets a "cut off" label, not a normal instruction fail.

## Acceptance Criteria

### Functional
Each box gets ticked when its file does its job.
- [ ] `instructions/conflict.py` loads the clash list. A test checks known clashes, for example lowercase and uppercase.
- [ ] `compose.py` builds prompts. Test: make 1,000 instruction sets and write a perfect answer for each by code. Every answer passes all its checks, so no set is impossible. Solo-only instructions never appear at k>1.
- [ ] `build_dataset.py` makes `datasets/ifeval_stack_pilot.jsonl`. It gives the same prompts every time and logs the biggest k it reached.
- [ ] `generate.py` saves the error label (`failure_class`), stop reason (`finish_reason`), and token count (`usage`) for each answer. The token limit grows with k. It resumes after a crash.
- [ ] `score.py` saves one row per instruction, with the error label and its position in the list. `langdetect` is seeded.
- [x] `analyze.py` saves 8 files in `results/`: `main_table.csv` (scores with error ranges), `capacity.csv` (k\* for each model), and `shape`, `baseline`, `type_groups`, `tradeoffs`, `position`, `family`.
- [ ] `figures.py` draws the heatmap, size curves, capacity chart, and paid-model chart.
- [ ] `run_pilot.py` runs the whole chain with one command.

### Validity / Quality gates
Checks that the results can be trusted.
- [ ] At k=1 to 3, our new prompts score within ±5 points of real IFEval for each model. Any bigger gap gets investigated.
- [ ] Each model's error rate (empty answers, API errors) is reported. Nothing is skipped.
- [ ] Anyone can repeat the run and get the same results: fixed model IDs, fixed seeds, `temperature=0`, seeded `langdetect`. `requirements.txt` lists the new packages (`statsmodels`, `scipy`, `matplotlib`/`seaborn`, optional `bambi`/`pymc`).

### Success metric for the pilot
- [ ] A draft phase diagram showing a **monotone-ish degradation in k** and a
  **visible size effect** (larger models hold higher k), with CIs — enough signal
  to justify scaling to Mid/Full.

## Risks & Mitigations

What can go wrong, and how we stop it:

1. **Impossible prompts give low scores.** Fix: the clash list, the 1,000-set test, and the check against real IFEval.
2. **k cannot go as high as 30.** Fix: find the highest possible k in Phase 1, and cap there.
3. **Empty answers scored wrong (the Qwen trap).** Fix: error labels, and report both scores.
4. **A cut-off answer fails a length rule.** Fix: a high fixed token limit (4096) for every prompt, and cut-off answers get a label.
5. **The language checker gives different results each run.** Fix: a fixed seed.
6. **Models give slightly different answers even at temperature 0** ([paper](https://arxiv.org/abs/2408.04667)). Fix: say so in the report. At mid/full, run the key prompts 3 times.
7. **Reviewers say "this was already done".** Fix: show what is new (sizes + k together) and cite the 3 papers.
8. **Models saw IFEval in training.** Fix: new topics that are not from IFEval.
9. **Thinking models use many tokens, so cost goes up.** Fix: log the cost and stop at $20.

## Implementation Phases

- **Phase 1 — Foundations (no API cost):** `registry.py`, `conflict.py`,
  `compose.py`, `topics.py`, `build_dataset.py`; reference-response test; determine
  max-`k` ceiling; native IFEval cross-check harness. *Gate:* 1,000-set validity
  test passes.
- **Phase 2 — Grid generation + scoring:** refactor `generate.py` (failure
  taxonomy, token budget) and `score.py` (per-instruction, failure-aware); run the
  pilot grid. *Gate:* failure rates sane, k≤3 agrees with native IFEval.
- **Phase 3 — Analysis + figures:** `analyze.py` (Wilson, clustered SE, k* fit,
  and the study aims; GLMM moved to future work) + `figures.py`; produce draft phase diagram. *Gate:* decide
  Mid/Full scale-up.

### Work Chunks

This is the list we follow for the pilot. All new code goes in `stage2/`.

**Phase 1: Build the prompts (no cost)**
1. **Setup.** Create the `stage2/` files. Use Google's IFEval code from `ifeval-replication/`. Add `config.py` with the 8 models and their sizes. Add the new packages to `requirements.txt` (`statsmodels`, `scipy`, `matplotlib`).
2. **Instruction list** (`registry.py`). Collect the 21 IFEval instruction types we can stack, and how to pick a setting for each one, for example the word count. The letter instruction uses only a–z.
3. **Clash list** (`conflict.py`). Load Google's clash list and add our 2 extra clashes. A test checks known clashes, for example lowercase and uppercase.
4. **Topic list** (`topics.py`). Write 60 or more writing topics that are not from IFEval.
5. **Prompt builder** (`compose.py`). Pick k instructions that do not clash, skip number settings that cannot both be true, and add a topic. Solo-only instructions appear only at k=1. Fixed seeds.
6. **Build the dataset** (`build_dataset.py`). Make 50 prompts for each k (1, 2, 3, 5, 8, 13), which is 300 prompts. The check in chunk 13 uses all 541 real IFEval prompts.
7. **Test the prompts.** Make 1,000 instruction sets and write a perfect answer for each by code. Every answer must pass all its checks. Log the biggest k reached (we found 14).

**Phase 2: Run and score**
8. **New `generate.py`.** For each answer, save the error label, the stop reason, and the token count. Thinking is off. The token limit is a fixed 4096. Log the cost of every call and stop at $20. Resume after a crash.
9. **New `score.py`.** Save one row per instruction, with the error label and the position in the list. Fixed seeds. Tests: an empty answer gives k labeled fails, not a crash. A cut-off answer gets a "cut off" label.
10. **Check models and prices.** Confirm all 8 model IDs and prices on OpenRouter again, just before the run.
11. **Small test run.** Run a few prompts on 1 or 2 cheap models. Count the empty and cut-off answers, and fix the token limit if needed.
12. **Full pilot run (5 open models).** The 5 open models answer the 300 new prompts (1,500 calls) and all 541 real IFEval prompts (2,705 calls). About 4,200 calls, about $2–3. Llama 3.2 3B was removed: its only provider on OpenRouter stayed busy (429). Llama 3.3 70B runs again too. We do not reuse its Stage 1 answers. The 2 paid models come later, after their own test (see Future Considerations).
13. **Score and check.** Score every answer. At k=1 to 3, our new prompts must score within ±5 points of the real IFEval prompts for each model. If not, find the bug in the prompt builder before going on.

**Phase 3: Analyze and report**
14. **Analyze** (`analyze.py`). Error ranges, both scores (with and without empty answers), k\* for each model (or "k\* > 13"), the position-in-the-list check, and my study aims (Statistics items 7–12).
15. **Charts** (`figures.py`). Draw the figures (the paid-model figure comes later, with the paid models).
16. **One command** (`run_pilot.py`). Runs the whole chain from build to charts.
17. **Report.** Write up the results, with one section for each study aim, update `README.md` for Stage 2, and decide if we go on to mid.

## Future Considerations
- GLMM: one model of all the results (`pass ~ log(size) + k + (1|instruction_type) + (1|topic) + (1|prompt_id)`, `bambi`/`pymc`), when there are more models and prompts.
- Paid models (GPT-5.1, Claude Sonnet 5.5): test first on about 20 prompts each (empty answers, cut-offs, thinking tokens), then run them.
- Scale to Mid/Full (more models, MoE total-vs-active analysis, 3× repeats, k→30).
- Position-controlled ablation (shuffle vs fixed instruction order).
- Per-instruction-type difficulty atlas; conflict-aware "hardest pairs".
- Paper draft (intro positions against ManyIFEval + IFScale).
- More prompts per k, so single types and single pairs have enough data.
- Error types (aim 4): omission, partial compliance, over-generalization, and collateral damage (one instruction followed breaks another). Do it fully when we have more prompts.
- Interventions: ask the model to self-check or to list the constraints first, generate then revise for each group of constraints, group or reorder instructions by priority, and compare how much each helps at low k and high k.

## Sources & References

### Origin
- **Brainstorm:** [docs/brainstorms/instruction-density-scaling-study-brainstorm.md](../brainstorms/instruction-density-scaling-study-brainstorm.md)
  — carried forward: hybrid axis (native k≤3 cross-check + synthetic stacking),
  open-weight + frontier analyzed separately, Pilot-first scale, reasoning models
  mixed into frontier band, conflict-matrix + within-family + failure-taxonomy
  guardrails.

### Internal
- Existing harness: `generate.py`, `score.py`, `config.py`, `ARCHITECTURE.md`.
- Prior corrected report (failure-confound motivation): `BENCHMARK_REPORT_CORRECTED.md`.
- Official IFEval registry/conflicts: `instruction_following_eval/instructions_registry.py`
  (`INSTRUCTION_DICT`, `INSTRUCTION_CONFLICTS`), `instructions.py`, `evaluation_lib.py`.

### External — related work to cite
- IFEval — Zhou et al. 2023, arXiv:2311.07911
- FollowBench — Jiang et al. ACL 2024, arXiv:2310.20410
- InFoBench — Qin et al. 2024, arXiv:2401.03601
- ComplexBench — Wen et al. NeurIPS 2024, arXiv:2407.03978
- **ManyIFEval / Curse of Instructions** — Harada et al. ICLR 2025, OpenReview R6q67CDBCH (primary competitor)
- When Instructions Multiply — EMNLP 2025, arXiv:2509.21051
- **IFScale** — Jaroslawicz et al. 2025, arXiv:2507.11538 (primary competitor)
- SIFo — Chen et al. EMNLP 2024, arXiv:2406.19999
- Multi-IF — 2024, arXiv:2410.15553
- CELLO — He et al. 2024, arXiv:2410.13382 · CFBench — arXiv:2408.01122
- ConInstruct (conflicting constraints) — arXiv:2511.14342
- 256 LLMs — arXiv:2510.18892 · Scaling Reasoning, Losing Control — arXiv:2505.14810
- Emergent Abilities — Wei et al. arXiv:2206.07682 · Mirage? — Schaeffer et al. arXiv:2304.15004

### External — methodology
- Adding Error Bars to Evals (clustered SE) — Miller 2024, arXiv:2411.00640
- Don't Use the CLT in LLM Evals — arXiv:2503.01747
- Order Matters / position bias (CDDI) — arXiv:2502.17204
- Lost in the Middle — Liu et al. TACL 2024
- Non-Determinism of "Deterministic" LLM Settings — arXiv:2408.04667
- Wilson score interval; `statsmodels` proportion_confint; `bambi`/`pymc` GLMM
