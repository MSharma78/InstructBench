---
title: "IFEval-Stack: Instruction-Density × Model-Size Scaling Study (Pilot)"
origin: docs/brainstorms/instruction-density-scaling-study-brainstorm.md
---

# ✨ IFEval-Stack: Instruction-Density × Model-Size Scaling Study (Pilot)

## Overview

Extend the existing IFEval harness (`Instruct-Bench`) into a controlled scaling
study that measures how instruction-following degrades as the **number of
simultaneous constraints `k`** grows, and how that degradation **scales with
model size**. The headline artifact is a 2D phase diagram (model × k → fraction
of instructions followed) plus a fitted **instruction-capacity scaling law
`k*(N)`** — the constraint count at which a model of `N` parameters collapses
below a pass-rate floor. Aimed at a publishable paper.

This plan covers the **Pilot tier** only (≈2,400 API calls, $5–15): prove the
method end-to-end and produce a draft phase diagram before committing to the Mid
/ Full tiers (see brainstorm: docs/brainstorms/instruction-density-scaling-study-brainstorm.md).

## Problem Statement / Motivation

Native IFEval prompts carry only 1–3 constraints, so they cannot answer "how many
instructions can a model follow at once, and does that capacity grow with size?"
The corrected prior report in this repo also exposed a measurement trap: Qwen
returned `None` for ~40% of prompts, and naively scoring only valid responses
inflated its rank. A rigorous study must (a) push `k` well beyond 3 with
*verifiable* constraints, (b) span a clean parameter ladder, and (c) separate
**generation failures** from **instruction failures**.

### Novelty (must be defended — two close competitors exist)

- **ManyIFEval / "Curse of Instructions"** (Harada et al., ICLR 2025,
  [paper](https://openreview.net/forum?id=R6q67CDBCH)): derives prompt-level accuracy `P(k) = p^k`, but caps at
  `k≤10` and **has no model-size axis** (one variant per family).
- **IFScale** (Jaroslawicz et al., 2025, [paper](https://arxiv.org/abs/2507.11538)): sweeps keyword density
  10→500 and finds three degradation patterns, but uses **frontier API models
  only** (no parameter ladder, opaque sizes), a **single keyword-only domain**,
  and derives **no capacity law**.
- **"256 LLMs"** ([paper](https://arxiv.org/abs/2510.18892)): finds size does *not* cleanly correlate with
  IF — but uses only `k=1`, so it cannot separate per-constraint failure from
  multi-constraint load.

**Our open gap:** the *joint* experiment — a dense, controlled **open-weight
parameter ladder (1B→405B)** crossed with a `k`-sweep up to 30 using the **full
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
├── generate.py          # CHANGED: grid loop, failure taxonomy, max_tokens(k)
├── score.py             # CHANGED: per-instruction pass lists, failure-aware
├── analyze.py           # NEW: per-(model,k) aggregates, Wilson CIs, k*, GLMM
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
analyze.py → scores/cells.csv (model×k aggregates + Wilson CI + clustered SE), scores/capacity.csv (k*(N))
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
- **`max_tokens` scales with k and any length requirement:**
  `max_tokens = clamp(512 + 256*k + words_required_headroom, 512, 4096)`.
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
3. **GLMM (optional).** A bigger model of the results. It tells you what matters most: model size, k, instruction type, or topic. Formula: `pass ~ log(size) + k + (1|instruction_type) + (1|topic) + (1|prompt_id)`. Tool: `bambi`/`pymc`.
4. **Scaling fit and k\*.** Draw a smooth S-shaped curve through the scores (`scipy.optimize.curve_fit`, formula `Acc(N) = L + (U−L)/(1+exp(−s·(logN−logN₀)))`). Then find **k\***, the k where a model drops below 50% of prompts fully passed (τ = 0.5). Give k\* an error range too (bootstrap).
5. **Main score: % of instructions followed.** This score changes smoothly. A strict "all instructions passed" score can drop suddenly and mislead you (Schaeffer et al., [paper](https://arxiv.org/abs/2304.15004)). Report "all passed" as the second score. Also check the ManyIFEval idea that all-pass ≈ (single pass rate)^k.
6. **Position in the list.** Does a model forget the instructions in the middle of the list more than the ones at the start or end? (Liu et al., "lost in the middle".) Position = `(j−1)/(k−1)`, from 0 (first) to 1 (last).

### Figures

1. **Heatmap (main figure).** A colored grid. Each row is a model, from smallest to biggest. Each column is a k (1, 2, 3, 5, 8, 13). Each box shows the % of instructions that model followed at that k, as a color. It shows at a glance where models start to fail. The color turns at 50%.
2. **Size curves (open models).** The x-axis is model size, and the y-axis is the % of instructions followed. There is one line for each k. It shows if bigger models follow more instructions, and if the gain gets smaller at high k. A shaded band around each line shows the error range. The Llama models are drawn bold, because they are one family in many sizes.
3. **Capacity chart.** The x-axis is model size, and the y-axis is k\*, the number of instructions a model can follow before it breaks. One point per model, with a fitted line. This is the main result: "a model of size N can follow about k instructions."
4. **Paid models (frontier).** GPT-5.1 and Claude Opus 4.8 drawn on top of the open-model curve. Their sizes are not public, so they appear as a band. It shows which open-model size they act like.
5. **Position in the list.** For each size group: does the model miss the instructions at the start, the middle, or the end of the list more often?

## Pilot Model Grid (exact OpenRouter IDs)

**Open-weight dense ladder (6)** — anchored by a 5-point *within-family* Llama 3.x
line (gold standard for isolating size):

| Model | OpenRouter ID | Params (dense) | $/M in–out | Role |
|-------|---------------|----------------|------------|------|
| Llama 3.2 1B | `meta-llama/llama-3.2-1b-instruct` | 1.23B | 0.027–0.201 | Llama line |
| Llama 3.2 3B | `meta-llama/llama-3.2-3b-instruct` | 3.2B | 0.051–0.335 | Llama line |
| Llama 3.1 8B | `meta-llama/llama-3.1-8b-instruct` | 8B | 0.02–0.03 | Llama line |
| Llama 3.3 70B | `meta-llama/llama-3.3-70b-instruct` | 70B | 0.1–0.32 | Llama line |
| Hermes 3 405B | `nousresearch/hermes-3-llama-3.1-405b` | 405B | 1–1 | Llama line\* |
| Gemma 3 27B | `google/gemma-3-27b-it` | 27B (dense) | 0.08–0.16 | cross-family |

\*Hermes-3 is a finetune of Llama-3.1-405B (Meta's own 405B-Instruct isn't on the
cheap OpenRouter tier). Same base/size; flag the finetune as a minor confound, or
swap if Meta-Instruct becomes available.

**Frontier (2, swappable)** — analyzed as a separate band:

| Model | OpenRouter ID | $/M in–out |
|-------|---------------|------------|
| GPT-5.1 | `openai/gpt-5.1` | 1.25–10 |
| Claude Opus 4.8 | `anthropic/claude-opus-4.8` | 5–25 |

Pilot grid: **8 models × k∈{1,2,3,5,8,13} × 50 prompts × 1 instantiation ≈ 2,400
calls**. Qwen3 14B and 32B were dropped from the pilot (ADR-009). Per-model volume is 300 calls, so even Opus stays within the $5–15 band.
MoE models (Qwen3-30B-A3B, Nemotron, gpt-oss) and the total-vs-active-param
analysis are **deferred to Mid/Full**.

## System-Wide Impact

- **Interaction graph:** `build_dataset` is the new upstream dependency; `score`
  and `analyze` now consume per-instruction rows, so `compare.py` (old 4-metric
  table) becomes a thin legacy view or is retired.
- **Error propagation:** generation failures must flow as *tagged* rows all the
  way to `analyze`, never silently dropped (the prior bug). Scoring must tolerate
  `None`/truncated responses without crashing.
- **State lifecycle:** JSONL append-cache means a crashed `generate` resumes;
  `build_dataset` must be deterministic (seeded) so resumed runs match prompts.
- **API surface parity:** the old single-axis path (`compare.py`) and the new grid
  path should share `config.MODELS`; keep one model registry.
- **Integration scenarios:** (1) synthetic k≤3 vs native IFEval agreement; (2) a
  hand-written "perfect" response passes all `k` checks (composition sanity); (3)
  a `None` response yields k tagged failures, not a crash; (4) truncated response
  is flagged, not counted as a clean instruction miss.

## Acceptance Criteria

### Functional
- [ ] `instructions/conflict.py` loads official `INSTRUCTION_CONFLICTS` + 2 implicit
  edges; unit test asserts known conflicts (e.g. `english_capital` vs `english_lowercase`).
- [ ] `compose.py` emits valid IFEval-schema records; for 1,000 sampled `k`-sets, a
  programmatically-constructed reference response passes **all** their checkers
  (proves no impossible sets). `constrained_response`/`json_format`/`two_responses`/
  `repeat_prompt` never appear at k>1.
- [ ] `build_dataset.py` produces `datasets/ifeval_stack_pilot.jsonl`, deterministic
  under fixed seed; logs the achieved max-`k` ceiling.
- [ ] `generate.py` records `failure_class`, `finish_reason`, `usage`; scales
  `max_tokens` with k; resumes from cache.
- [ ] `score.py` outputs per-instruction rows incl. `gen_failure` + `position_index`;
  `langdetect` seeded.
- [ ] `analyze.py` outputs `cells.csv` (Wilson CI + clustered SE) and `capacity.csv`
  (`k*` per model w/ CI).
- [ ] `figures.py` produces the phase-diagram heatmap, open-weight scaling curves,
  `k*(N)` plot, and frontier overlay.
- [ ] `run_pilot.py` runs the whole pipeline for the PILOT preset.

### Validity / Quality gates
- [ ] Synthetic `k≤3` pass rates agree with native IFEval within a pre-registered
  margin (e.g. ±5 pts) per model; deviations investigated.
- [ ] Generation-failure rate reported per model; no silent drops.
- [ ] Reproducible: pinned model IDs + dated OpenRouter snapshot, fixed seeds,
  `temperature=0`, `langdetect` seeded; `requirements.txt` updated
  (`statsmodels`, `scipy`, `matplotlib`/`seaborn`, optional `bambi`/`pymc`).

### Success metric for the pilot
- [ ] A draft phase diagram showing a **monotone-ish degradation in k** and a
  **visible size effect** (larger models hold higher k), with CIs — enough signal
  to justify scaling to Mid/Full.

## Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| Composition produces impossible constraint sets → artificially low scores | Reuse official conflict graph + 2 implicit edges; 1,000-set reference-response test; k≤3 native cross-check |
| Max compatible `k` ceiling < 30 | Verify ceiling in Phase 1; cap k-levels to what the graph supports; document |
| Generation failures mis-scored (Qwen `None` trap) | Failure taxonomy, tagged rows, dual reporting |
| Truncation fails length constraints spuriously | `max_tokens(k)`; flag `finish_reason=="length"` |
| `langdetect` nondeterminism | `DetectorFactory.seed = 0` |
| temp=0 ≠ deterministic on served models (arXiv:2408.04667) | Report caveat; for headline cells optionally 3× repeat at Mid/Full |
| Reviewer: "ManyIFEval/IFScale already did this" | Position on size-axis + k*(N) law + open ladder + full-atom vocab; cite & differentiate explicitly |
| Contamination (IFEval in training data) | Fresh non-IFEval topics; report native-vs-synthetic delta |
| Cost overrun from reasoning tokens | Usage logging + spend ceiling; pilot volume tiny |

## Implementation Phases

- **Phase 1 — Foundations (no API cost):** `registry.py`, `conflict.py`,
  `compose.py`, `topics.py`, `build_dataset.py`; reference-response test; determine
  max-`k` ceiling; native IFEval cross-check harness. *Gate:* 1,000-set validity
  test passes.
- **Phase 2 — Grid generation + scoring:** refactor `generate.py` (failure
  taxonomy, token budget) and `score.py` (per-instruction, failure-aware); run the
  pilot grid. *Gate:* failure rates sane, k≤3 agrees with native IFEval.
- **Phase 3 — Analysis + figures:** `analyze.py` (Wilson, clustered SE, k* fit,
  optional GLMM) + `figures.py`; produce draft phase diagram. *Gate:* decide
  Mid/Full scale-up.

### Work Chunks

The 3 phases, cut into 9 small steps. All new code goes in `stage2/`.

**Phase 1: Foundations (no cost)**
1. Instruction list: collect the IFEval instruction types we can reuse.
2. Clash list: mark the instruction pairs that cannot go together.
3. Prompt builder: pick k instructions that do not clash, and add a topic.
4. Build the dataset: make 50 prompts for each k and check them.

**Phase 2: Run and score**
5. Small test run: a few prompts on 1 or 2 cheap models.
6. Full pilot run: 8 models × 6 k-levels × 50 prompts.
7. Score: run Google's checkers on every answer.

**Phase 3: Analyze**
8. Analyze: find the k where each model breaks.
9. Charts and report.

## Future Considerations
- Scale to Mid/Full (more models, MoE total-vs-active analysis, 3× repeats, k→30).
- Position-controlled ablation (shuffle vs fixed instruction order).
- Per-instruction-type difficulty atlas; conflict-aware "hardest pairs".
- Paper draft (intro positions against ManyIFEval + IFScale).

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
