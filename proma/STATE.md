# STATE — IFEval-Stack

- **state:** active
- **current_epic:** EPIC-03 — Analysis, Figures & Scale-Up Decision
- **current_task:** (none) — all pilot tasks done
- **task_started:** (none)
- **last_completed:** TASK-018 — README for Stage 2
- **session_start:** 2026-06-28

## Open Flags

### Yellow
- (none)

### Red
- (none)

## Daily Summary (tick-00)
ProMa infused into Instruct-Bench and seeded from the Pilot plan (docs/plans/ifeval-stack-scaling-study-pilot-plan.md). 3 epics, 14 tasks, 3 inbox gates, 8 ADRs created. Phase-1 foundation work (registry/conflict/compose/topics/dataset) is unblocked and ready; generation work waits on IN-001 (API + budget).

## Progress Log
- 2026-06-28: Project scaffolded via ProMa (manual /proma:init equivalent), seeded from Pilot plan.
- 2026-06-28: Roadmap = 3 epics mapped to plan phases; backlog = 14 tasks from acceptance criteria; 8 ADRs carried from brainstorm.
- 2026-06-28: Review fix — TASK-004 status open→blocked (had unmet deps). Repointed epic-level blockers to gate tasks: TASK-008/009 → TASK-007, TASK-012 → TASK-011 (so they auto-unblock on gate completion).
- BACKLOG rewritten to match the 17 work chunks in the plan (TASK-001..017). IN-001..003 resolved. Models: Llama 3B/8B/70B, Gemma 3 4B/12B/27B, GPT-5.1, Claude Sonnet 5.5. Thinking off. Stop at $20.
- TASK-001 — stage2/ folders, config.py (paths, 8 models, run settings), and Stage 2 packages in requirements.txt done. Packages installed in venv. TASK-001 done.
- TASK-002 done: stage2/registry.py (25 types, 4 solo-only, 21 stackable, make()).
- TASK-003 done: stage2/conflict.py (CLASHES, EXTRA, clashes()) and stage2/test_conflict.py (all tests pass).
- TASK-004 in progress: stage2/topics.py has 60 topics (45 by Claude, 15 by me). No overlap with IFEval prompts. 3 false-premise topics reworded. TASK-004 done.
- TASK-005 done: stage2/compose.py (pick, build, ok). 3,000 test prompts, 0 impossible. Second Google bug found (nth paragraph can be 1 more than the paragraph count). Add it to the Stage 2 report (TASK-017).
- TASK-006 done: stage2/datasets/pilot.jsonl (300 prompts, 50 per k). Same seed gives the identical file.
- TASK-007 done: perfect.py + test_prompts.py. Found 5 kinds of impossible prompts (19 of our 300). Fixed in compose.py ok(), dataset rebuilt, 0 impossible. Google bugs now tracked in docs/google-ifeval-bugs.md (3 so far). EPIC-01 done.
- TASK-008 done: stage2/generate.py (token limit base 1024, labels, cost, resume, $20 stop, 10-empty stop). Tested with a fake model, no API calls.
- TASK-009 done: stage2/score.py + test_score.py. Fake-answer end-to-end check passes.
- TASK-010 done: stage2/check_models.py (first check saved at the end of the file). All 8 models available, prices unchanged. Full run for 6 open models estimated at $0.59 to $1.68.
- TASK-011 partly done: Gemma 3 4B test passed (18/18 ok, cost sent, 0 cut off). Llama 3.2 3B 429 (single provider busy); ask() retries raised to 8 tries / ~4 min; Llama 3.2 3B switched off in config.py for now. OpenRouter credit left: about $5.26.
- TASK-012: Gemma 3 4B done (841 prompts, $0.06). 15 cut-offs (mostly IFEval k=1 long documents). Token limit changed to a fixed 4096 for every prompt and model. The 15 were asked again (new answers replace the old ones): 14 now ok (longest 2,688 tokens), 1 still cut off (a repetition loop at k=13).
- TASK-012: Llama 3.1 8B done (841 prompts, $0.034). 826 ok, 15 cut off (all repetition loops), 0 empty. All passed drops below 50% at k=3. Total spent: $0.09.
- TASK-012: Llama 3.3 70B done (841 prompts, $0.33). 827 ok, 14 cut off (all repetition loops), 0 empty. All passed below 50% at about k=5. Total spent: $0.42. Llama 3.2 3B background check stopped on request; do not test it again until I say.
- TASK-012: Gemma 3 12B done (841 prompts, $0.088). 838 ok, 3 cut off (2 loops, 1 long math answer), 0 empty. All passed about 50% at k=5. Total spent: $0.51.
- TASK-012: Gemma 3 27B done (841 prompts, $0.14). 841 ok, 0 cut off, 0 empty. The run was stopped once by low memory on the computer and resumed. Total spent: $0.64.
- Llama 3.2 3B tested again: still busy (429). Removed from the study (config, plan, ADR-006). TASK-011 and TASK-012 done.
- Study aims added to the plan (Statistics 7–12, Figures 6–9) and to TASK-014, 015, 017. Error types and interventions moved to Future Considerations. TASK-013 unchanged.
- TASK-013 done: score.py gave 12,170 rows, 0 missing. Fairness check (check.py, k=1 to 3): all 5 models within ±5 of Google's prompts, biggest difference 2.4. Result saved at the end of check.py. Google bug 4 added (no-word answer passes the language checks). EPIC-02 done.
- TASK-014 part 1 done: analyze.py main table -> results/main_table.csv. Prompts fully passed below 50% between k=3 and k=5 for every model, 0-4% at k=13. Result saved at the end of analyze.py and in BACKLOG.
- TASK-014 part 2 done: capacity k* -> results/capacity.csv. Strict k* 3.0 to 4.2; bigger is better in both families; Llama 70B = Gemma 27B = 4.2.
- TASK-014 part 3 done: shape -> results/shape.csv. Small models drop steadily, bigger models fall like a cliff. Knee at k=2 -> 3 for all. analyze.py can now run 1 part: python analyze.py 3.
- TASK-014 part 4 done: baseline -> results/baseline.csv. Instructions interfere from k=5-8; at k=13 all models 6-17 points below their solo prediction.
- TASK-014 part 5 done: type groups -> results/type_groups.csv, results/tradeoffs.csv. Length rules dropped first, keywords kept best, similar order across models (0.61).
- TASK-014 part 6 done: position -> results/position.csv. No lost-in-the-middle; position matters only for Llama 70B (forgets the first instructions at k=13).
- TASK-014 part 7 done: family -> results/family.csv. Bigger is better in both families; Llama gain grows with k, Gemma gain flat with smaller returns per step. All 7 parts done.
- TASK-014 done. Plan and ROADMAP updated: real file names (results/*.csv), 2-number k* curve, GLMM moved to Future Considerations.
- TASK-015 part 1 done: figures.py heatmap -> figures/1_heatmap.png. Colors checked for colorblind safety (validator: all pass).
- TASK-015 done: 8 figures in stage2/figures/, each opened and checked. shape.csv now also holds each shape's 2 numbers.
- TASK-016 done: run_pilot.py. Free-mode test gave files identical to the committed ones.
- TASK-017 done: docs/report.md. All numbers checked against the result files. EPIC-03 exit criteria 3/3. README update split out as TASK-018.
- TASK-018 done: README.md covers both stages. EPIC-03 done. All 18 pilot tasks done.

## Boot Log
- 2026-06-28: ProMa initialized for "IFEval-Stack" — instruction-density × model-size scaling study of LLM instruction-following.
- Created: STATE.md, ROADMAP.md, BACKLOG.md, INBOX.md, decisions/INDEX.md + ADR-001..008, archive/, TODO.md, PROGRESS.md.
- Seeded: EPIC-01..03, TASK-001..014, IN-001..003, ADR-001..008.
- Status: Phase-1 tasks open; IN-001 (API/budget), IN-002 (frontier picks), IN-003 (pre-registration) pending.

## Self-Heal Log
(none)
