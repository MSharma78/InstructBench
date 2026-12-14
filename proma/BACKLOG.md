# BACKLOG — Agent Work Queue

One task for each work chunk in the plan (docs/plans/ifeval-stack-scaling-study-pilot-plan.md). Do them in order.

---

## Active

(none)

---

## Completed

### TASK-018 — README for Stage 2
- **status:** done
- **epic:** EPIC-03
- **blocked_by:** (none)
- **summary:** Update `README.md` so it covers Stage 2: what the study is, the main findings, how to run it, and a link to docs/report.md. Split out of TASK-017.
- **outcome:** README.md rewritten for the whole project: Stage 2 first (models, main findings, heatmap, run_pilot.py commands, file list), then Stage 1, the 4 Google bugs (link), shared setup, references. Link to docs/report.md.

### TASK-017 — Report
- **status:** done
- **epic:** EPIC-03
- **blocked_by:** (none)
- **summary:** Write up the results, with one section for each study aim, and update `README.md` for Stage 2. Include the Google IFEval bugs listed in docs/google-ifeval-bugs.md.
- **outcome:** docs/report.md: full report from the Stage 1 replication to all Stage 2 findings, 22 sections + appendix, 8 figures inside, all 4 Google bugs. Every number checked against the result files. README update split out as TASK-018.

### TASK-016 — One command (run_pilot.py)
- **status:** done
- **epic:** EPIC-03
- **blocked_by:** (none)
- **summary:** Runs the whole chain from build to charts.
- **outcome:** stage2/run_pilot.py runs build -> generate -> score -> check -> analyze -> figures, stops at the first failure. Safety: model calls only with --generate (and only unanswered prompts), prompt file rebuilt only with --rebuild. Test in free mode: steps 3-6 in about 50 s, every output file identical to the committed ones (git: no change).

### TASK-015 — Charts (figures.py)
- **status:** done
- **epic:** EPIC-03
- **blocked_by:** (none)
- **summary:** Draw the figures in the plan: heatmap, size curves, capacity, position, shape of the drop, baseline vs real, type groups, trade-offs. The paid-model figure comes later. (ADR-002, ADR-004)
- **outcome:** stage2/figures.py, 8 parts, 8 png files in stage2/figures/ (python figures.py, or some parts: python figures.py 2 5). Model colors fixed and checked with the colorblind validator (all pass); llama = circle, gemma = square. Every figure opened and checked. analyze.py part 3 now also saves the 2 numbers of each shape in shape.csv (AIC values unchanged), so figure 4 can draw the curves. Paid-model figure waits for the paid models.
  - Part 1 done: figures/1_heatmap.png (2 heatmaps: instructions followed and prompts fully passed, models by size, numbers in every box).
  - Parts 2-8 done: 2_size_curves, 3_capacity, 4_shape, 5_baseline, 6_type_groups, 7_tradeoffs (thin language row in gray), 8_position.

### TASK-014 — Analyze (analyze.py)
- **status:** done
- **epic:** EPIC-03
- **blocked_by:** (none)
- **summary:** Error ranges, both scores (with and without empty answers), k* for each model (or "k* > 13"), and the position-in-the-list check. Plus the study aims (plan, Statistics items 7–12): independence baseline, shape of the drop and knee, 9 type groups and position at k≥5, family comparison, trade-off ranking, instruction vs prompt level.
- **outcome:** stage2/analyze.py, 7 parts, 8 files in stage2/results/ (python analyze.py, or 1 part: python analyze.py 3). Full result tables at the end of analyze.py. Rerun gives identical files. GLMM moved to future work. k* uses a 2-number S-curve (k*, slope), not the plan's 4-number one.
  - Part 1 done, main table (results/main_table.csv): prompts fully passed drop from 82-92% at k=1 to 0-4% at k=13; every model falls below 50% between k=3 and k=5. Instructions followed drop slowly, from 82-92% to 66-82%. Bigger models hold better at high k in both families (k=13: Llama 66 -> 82, Gemma 75 -> 79 -> 81). Instructions followed at k=5 is higher than at k=3 for 4 models (check in part 5). Cut-off answers change prompt scores by at most 1.3 points. Loose > strict, most at high k.
  - Part 2 done, capacity k* (results/capacity.csv, tau 0.5, s-curve fit + 1000 bootstraps): strict k* Llama 8B 3.0 (2.6-3.4), Llama 70B 4.2 (3.7-4.8), Gemma 4B 3.4 (2.8-4.0), Gemma 12B 3.9 (3.4-4.5), Gemma 27B 4.2 (3.7-4.8). Every model handles only about 3-4 instructions. Bigger is better in both families (Llama ranges do not overlap). About 9x size adds about 1 instruction. Llama 70B = Gemma 27B. Loose k* 0.5-1 higher. Slope about 2 for all models.
  - Part 3 done, shape of the drop (results/shape.csv, linear vs exponential vs cliff, AIC): prompts fully passed: small models drop steadily (Llama 8B linear, Gemma 4B exponential), bigger models stay high then fall (cliff: Llama 70B, Gemma 27B; Gemma 12B cliff = exponential). Instructions followed: no clear shape (all 3 fit the same). Knee at k=2 -> 3 for every model (22-30 points per added instruction). AIC gaps only 2-4: a hint, not proof.
  - Part 4 done, independence baseline (results/baseline.csv, solo rates from the 355 k=1 prompts): real = predicted at k=1-3; real falls below the prediction from k=5-8; at k=13 every model follows 6-17 points fewer instructions than its solo rates predict (instructions interfere). Llama 70B interferes most on prompts fully passed (28% predicted vs 2% real at k=13). k=5 prompts hold slightly easier types (+1-2 points predicted), part of the k=5 bump. Gemma 27B 'help' at k=1-2 comes from mixing in Google's k=1 prompts.
  - Part 5 done, type groups and trade-offs (results/type_groups.csv, results/tradeoffs.csv): models drop mostly the same groups (spearman 0.61). Length rules dropped first (last for 4 of 5, 17-35 points). Keywords kept best by all (rank 1). Punctuation kept well. Change of case drops 21-28 points for 4 of 5. Llama 70B drops start/end by 34. Language too rare at high k to judge; Gemma follows language alone only 39-56%.
  - Part 6 done, position (results/position.csv, k=5/8/13, start/middle/end + slope with clustered range, raw and type-adjusted): no lost-in-the-middle (middle never worst). Position does not matter for 4 of 5 models after the type adjustment. Gemma 4B/12B end dip at k=5 is the type mix. Llama 70B forgets the first instructions in long lists (k=13: 74% start vs 88% middle; +12 type-adjusted, range 3.8-20.6).
  - Part 7 done, family (results/family.csv, paired on the same prompts, clustered ranges): bigger is better in both families (all-k instructions gain: Llama 8B->70B +12.3, Gemma 4B->27B +5.6, both real). Llama's gain grows with k (+4 at k=1 to +16 at k=13); Gemma's does not. Gemma returns shrink: 4B->12B +3.8, 12B->27B +1.9. Prompt-level gains peak at k=2-3 and vanish at k=13.

### TASK-013 — Score and check
- **status:** done
- **epic:** EPIC-02
- **blocked_by:** (none)
- **summary:** Score every answer. At k=1 to 3, our new prompts must score within ±5 points of the real IFEval prompts for each model. If not, find the bug in the prompt builder. GATE for EPIC-02. (ADR-001)
- **outcome:** score.py run on all answers: 12,170 rows in stage2/scores/per_instruction.jsonl (2,434 instructions per model x 5), 0 answers missing. Instructions followed (strict, all 841 prompts): Llama 3.1 8B 76.0%, Gemma 3 4B 81.2%, Gemma 3 12B 84.7%, Gemma 3 27B 86.1%, Llama 3.3 70B 87.9%. Fairness check (stage2/check.py, k=1 to 3, ours vs Google's, strict): Llama 3.1 8B 83.3 vs 81.7 (1.7), Llama 3.3 70B 90.3 vs 92.7 (2.4), Gemma 3 4B 82.3 vs 84.7 (2.3), Gemma 3 12B 87.7 vs 87.6 (0.0), Gemma 3 27B 90.0 vs 88.1 (1.9). All 5 pass the ±5 limit, biggest difference 2.4. No bias one way. Google bug 4 found (an answer with no words passes the language checks). Answer labels per model are in the TASK-012 lines of STATE.md.

### TASK-012 — Full pilot run (5 open models)
- **status:** done
- **epic:** EPIC-02
- **blocked_by:** (none)
- **summary:** The 5 open models answer the 300 new prompts (1,500 calls) and all 541 real IFEval prompts (2,705 calls). About 4,200 calls. Llama 3.3 70B runs again too. The 2 paid models come later. (ADR-006)
- **outcome:** 5 models x 841 answers in stage2/responses/ (Gemma 3 4B, 12B, 27B, Llama 3.1 8B, 3.3 70B). Total cost $0.64. Llama 3.2 3B removed: its only provider stayed busy (429).

### TASK-011 — Small test run
- **status:** done
- **epic:** EPIC-02
- **blocked_by:** (none)
- **summary:** Run a few prompts on 1 or 2 cheap models. Count the empty and cut-off answers, and fix the token limit if needed.
- **outcome:** stage2/test_run.py (uses the real ask() and score_one()). Gemma 3 4B: 18/18 ok, 0 empty, 0 cut off, cost sent for every call ($0.0012 total), longest answer 977 tokens, 75.3% instructions followed. Llama 3.2 3B: every call failed with 429 — its only OpenRouter provider (Parasail) is rate-limited upstream. Fix: ask() now tries 8 times with waits up to 60 s (about 4 minutes). Llama 3.2 3B tried again later: still busy, so it was removed from the study. All other models have 4-7 providers.

### TASK-010 — Check models and prices
- **status:** done
- **epic:** EPIC-02
- **blocked_by:** (none)
- **summary:** Confirm all 8 model IDs and prices on OpenRouter again, just before the run.
- **outcome:** stage2/check_models.py reads OpenRouter's public model list (free, no key) and prints a table. The first check is saved as a comment at the end of the file. All 8 models available, prices unchanged. 6 open models accept temperature and max_tokens; the 2 paid models do not accept temperature. Estimated full run for the 6 open models: about $0.59 to $1.68.

### TASK-009 — New score.py
- **status:** done
- **epic:** EPIC-02
- **blocked_by:** (none)
- **summary:** Save one row per instruction, with the error label and the position in the list. Fixed seeds. Tests: an empty answer gives k labeled fails, not a crash. A cut-off answer gets a "cut off" label. (ADR-007)
- **outcome:** stage2/score.py: last try wins per prompt, strict + loose check, one row per instruction (model, size, family, source, key, k, instruction, position, strict, loose, label), missing answers counted and printed. stage2/test_score.py passes (empty and api_error give k failed rows, cut_off label kept, positions 1..k). End-to-end with fake answers: 1,600/1,600 pilot rows pass with perfect answers, 0/834 IFEval rows pass with empty answers.

### TASK-008 — New generate.py
- **status:** done
- **epic:** EPIC-02
- **blocked_by:** (none)
- **summary:** For each answer, save the error label, the stop reason, and the token count. Thinking is off. The token limit is a fixed 4096. Log the cost of every call and stop at $20. Resume after a crash. (ADR-007)
- **outcome:** stage2/generate.py: loads 841 prompts (300 pilot + 541 IFEval, tagged by source), token limit 1024 + 256*k (+2 per required word, max 4096; base raised from 512 after Stage 1 answers showed 512 would cut off 15 Llama and 9 Gemma answers), one call with 5 retries, labels ok/empty/cut_off/api_error, cost from OpenRouter, resume, $20 stop, stop a model after 10 empty answers. Tested with a fake model: stop, empty-stop and resume work. To check in TASK-011: OpenRouter cost field, token limits at k=5-13.

### TASK-007 — Test the prompts
- **status:** done
- **epic:** EPIC-01
- **blocked_by:** (none)
- **summary:** Make 1,000 instruction sets and write a perfect answer for each by code. Every answer must pass all its checks. Log the biggest k reached (we found 14). GATE for EPIC-01.
- **outcome:** stage2/perfect.py writes a fake perfect answer from the rules. stage2/test_prompts.py tests 1,000 extra prompts + the 300 real ones (140 answer sizes each). First run: 89 of 1,300 impossible (19 of our 300). 5 new rules added to ok() in compose.py. Dataset rebuilt. Final run: 0 impossible. Biggest k: 14. Google bugs logged in docs/google-ifeval-bugs.md.

### TASK-006 — Build the dataset (build_dataset.py)
- **status:** done
- **epic:** EPIC-01
- **blocked_by:** (none)
- **summary:** Make 50 prompts for each k (1, 2, 3, 5, 8, 13), which is 300 prompts. Same prompts on every build. Throw away any prompt that is the same as one already made.
- **outcome:** stage2/build_dataset.py saves stage2/datasets/pilot.jsonl: 300 prompts (50 per k), all different, keys 1-300. A second build gives the identical file. Google's read_prompt_list loads it.

### TASK-005 — Prompt builder (compose.py)
- **status:** done
- **epic:** EPIC-01
- **blocked_by:** (none)
- **summary:** Pick k instructions that do not clash, skip number settings that cannot both be true, and add a topic. Solo-only instructions appear only at k=1. Fixed seeds.
- **outcome:** stage2/compose.py: pick(k), build(k, key), ok(settings). Picks k non-clashing types (retries until it finds k), writes the prompt in IFEval format, and rebuilds when settings are impossible. Tested: 3,000 prompts, 0 impossible. Found a second Google bug: nth_paragraph_first_word uses random.randint(1, num_paragraphs + 1), so it can ask for paragraph 5 out of 4 (impossible).

### TASK-004 — Topic list (topics.py)
- **status:** done
- **epic:** EPIC-01
- **blocked_by:** (none)
- **summary:** Write 60 or more writing topics that are not from IFEval. (ADR-008)
- **outcome:** stage2/topics.py: 60 topics (45 by Claude, 15 by me). No duplicates, no overlap with IFEval prompts, no false-premise topics.

### TASK-003 — Clash list (conflict.py)
- **status:** done
- **epic:** EPIC-01
- **blocked_by:** (none)
- **summary:** Load Google's clash list and add our 2 extra clashes. A test checks known clashes, for example lowercase and uppercase. (ADR-005)
- **outcome:** stage2/conflict.py: CLASHES (Google's list made two-way with conflict_make, plus our 2 extra clashes), clashes(a, b). An instruction clashes with itself, so no type appears twice. stage2/test_conflict.py passes.

### TASK-002 — Instruction list (registry.py)
- **status:** done
- **epic:** EPIC-01
- **blocked_by:** (none)
- **summary:** Collect the 21 IFEval instruction types we can stack, and how to pick a setting for each one, for example the word count. The letter instruction uses only a–z.
- **outcome:** stage2/registry.py: ALL (25 types), SOLO_ONLY (4), STACKABLE (21), and make(name, **settings). Google's instructions pick their own random settings, and the letter instruction picks only a–z. repeat_prompt needs prompt_to_repeat (handled in TASK-005). Tested: same seed gives the same instruction.

### TASK-001 — Setup
- **status:** done
- **epic:** EPIC-01
- **blocked_by:** (none)
- **summary:** Create the `stage2/` files. Use Google's IFEval code from `ifeval-replication/`. Add `config.py` with the 8 models and their sizes. Add the new packages to `requirements.txt` (`statsmodels`, `scipy`, `matplotlib`).
- **outcome:** stage2/ folders (datasets, responses, scores, figures), stage2/config.py (paths, 8 models, run settings), statsmodels/scipy/matplotlib added to requirements.txt and installed in venv.

