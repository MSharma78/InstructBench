# ROADMAP — IFEval-Stack

**Terminal goal:** A publishable instruction-density × model-size scaling study: a 2D phase diagram (model × k → fraction of instructions followed) and a fitted instruction-capacity law k*(N), built on the IFEval verifiable-checker harness. Pilot tier first.

**Plan of record:** docs/plans/ifeval-stack-scaling-study-pilot-plan.md
**Origin brainstorm:** docs/brainstorms/instruction-density-scaling-study-brainstorm.md

---

### EPIC-01 — Foundations: Synthetic Instruction Composer & Dataset
- **status:** done
- **created:** 2026-06-28
- **closed:** (empty)
- **exit_criteria:**
  - [x] Official `INSTRUCTION_CONFLICTS` + 2 implicit edges loaded; conflict unit test passes
  - [x] `compose.py` emits valid IFEval-schema records; 1,000-set reference-response test passes (no impossible sets); solo atoms never at k>1
  - [x] `build_dataset.py` produces `datasets/ifeval_stack_pilot.jsonl` deterministically; max-k ceiling logged
  - [x] ≥60 fresh non-IFEval topics in `topics.py`
- **blocked_by:** (none)
- **blocks:** EPIC-02, EPIC-03

---

### EPIC-02 — Grid Generation & Scoring
- **status:** done
- **created:** 2026-06-28
- **closed:** (empty)
- **exit_criteria:**
  - [x] `generate.py` records failure_class/finish_reason/usage; thinking off; fixed max_tokens 4096; stops at $20; resumes from cache
  - [x] `score.py` emits per-instruction rows incl. gen_failure + position_index; langdetect seeded
  - [x] Pilot run complete (5 open models × 300 new prompts + 541 real IFEval prompts; paid models later)
  - [x] Synthetic k≤3 agrees with native IFEval within pre-registered margin; failure rates reported per model
- **blocked_by:** EPIC-01
- **blocks:** EPIC-03

---

### EPIC-03 — Analysis, Figures & Scale-Up Decision
- **status:** active
- **created:** 2026-06-28
- **closed:** (empty)
- **exit_criteria:**
  - [x] `analyze.py` outputs results/main_table.csv (Wilson CI + clustered SE), results/capacity.csv (k* per model w/ CI), and 6 more result files (shape, baseline, type_groups, tradeoffs, position, family)
  - [x] `figures.py` produces phase-diagram heatmap, open-weight scaling curves, k*(N) law, serial-position, plus shape, baseline, type groups, trade-offs (frontier overlay waits for the paid models)
  - [x] Draft phase diagram shows degradation-in-k + visible size effect with CIs
  - [ ] Go/no-go decision recorded on scaling to Mid/Full
- **blocked_by:** EPIC-02
- **blocks:** (paper draft — future)

---

## Closed Epics

_(Epics move here on closure.)_

## Deferred Epics

_(Epics move here when deferred via human approval.)_
