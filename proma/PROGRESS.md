# PROGRESS — IFEval-Stack

## Epic Status

| Epic | Title | Status | Exit Criteria Met | Created |
|---|---|---|---|---|
| EPIC-01 | Foundations: Synthetic Composer & Dataset | done | 4/4 | 2026-06-28 |
| EPIC-02 | Grid Generation & Scoring | done | 4/4 | 2026-06-28 |
| EPIC-03 | Analysis, Figures & Scale-Up Decision | done | 3/3 | 2026-06-28 |

## Recent Activity

- 2026-06-28: ProMa infused into Instruct-Bench, seeded from the Pilot plan. 3 epics, 14 tasks, 3 inbox gates, 8 ADRs.
- BACKLOG rewritten as 17 tasks to match the plan's work chunks. All 3 inbox questions answered.
- TASK-012 done: 5 open models x 841 answers, $0.64. Llama 3.2 3B removed (provider busy).
- TASK-013 done: our prompts are fair (all 5 models within ±5 of Google's at k=1 to 3, biggest difference 2.4). EPIC-02 done.
- TASK-014 done: analyze.py, 7 parts, 8 result files. GLMM moved to future work.
- TASK-015 done: 8 figures (heatmap, size curves, capacity, shape, baseline, type groups, trade-offs, position).
- TASK-016 done: run_pilot.py, one command for the whole pilot; test gave identical files.
- TASK-017 done: docs/report.md, the full pilot report. README update split out as TASK-018.
- TASK-018 done: README.md covers both stages. EPIC-03 done. All pilot tasks done.

## Metrics

- **Epics:** 0 active, 0 planned, 3 complete
- **Tasks:** 0 open, 0 in progress, 0 blocked, 18 done (18 total: one for each work chunk, plus TASK-018)
- **Inbox:** 0 pending, 3 resolved
- **Decisions:** 8 (ADR-001..008)
