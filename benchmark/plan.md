# Plan: new benchmark

300 prompts. Each prompt asks for a 10-paragraph expository essay with 100 instructions. 7 open models answer every prompt. I measure the share of instructions each model follows.

All decisions are in `brainstorm.md`. This file holds only the tasks.

## How I use this plan

- Do the tasks in order. Each task needs the tasks before it.
- Tick the box when the task is done: `- [x]`.
- **Who** says who does the work: Claude, me, or both. "Review" means I read the output and approve it.
- **Done when** says how I know the task is finished.
- Commit after each task. All files stay in `benchmark/`.

## Workflow at a glance

1. **Setup:** folders and settings.
2. **Inputs:** topics, word list, instruction wording and number ranges.
3. **Checkers:** code that checks each instruction as pass or fail.
4. **Fairness:** clash rules and the perfect-answer test.
5. **Dataset:** build the 300 prompts.
6. **Pilot run:** check the models on a few prompts.
7. **Full run:** 7 models × 300 prompts.
8. **Scoring and analysis:** scores, tables and figures.
9. **Write-up:** report, README and release.

---

## Phase 1: Setup

- [ ] **T01. Folder and settings**
  - Who: Claude
  - Make the folders `datasets/`, `responses/`, `scores/`, `results/` and `figures/`.
  - Write `config.py`: folder paths, the 7 models, seed, token limit 8,192, temperature 0 and cost limit.
  - Done when: `config.py` imports without errors.

- [ ] **T02. OpenRouter caller**
  - Who: Claude
  - Copy the working caller from `bench/generate.py` into `benchmark/` and cut it down to what this benchmark needs.
  - Done when: one test request to 1 model returns an answer.

## Phase 2: Inputs

- [ ] **T03. 100 topics**
  - Who: Claude writes, I review.
  - Write `topics.py` with 100 expository topics in areas such as science, history, nature, technology, daily life and food.
  - Rules: no repeats, nothing sensitive, every topic fits 10 paragraphs.
  - Done when: I approve the list.

- [ ] **T04. Word list for Way 1**
  - Who: Claude makes, I review.
  - Write `words.py` with about 1,000 common English nouns.
  - Remove words with double letters, words that are numbers, and words that look like the P1 to P10 marks.
  - Done when: I approve the list.

- [ ] **T05. Wording of each instruction type**
  - Who: Claude writes, I review.
  - Write one fixed sentence for each of the 20 types: 4 Way 1 types and 16 Way 2 types.
  - Example: "P7 has fewer than {n} words."
  - Done when: I approve all 20 sentences.

- [ ] **T06. Number ranges**
  - Who: Claude proposes, I approve.
  - For each type with a number, choose the range the code can pick from. Example: "fewer than {n} words", with n from 30 to 80.
  - Each range must not be too tight (impossible) or too loose (free).
  - Done when: I approve all ranges.

- [ ] **T07. Mix of the Way 1 types**
  - Who: Claude proposes, I decide.
  - Decide how many of the 4 Way 1 types go into one prompt. Example: 40 "use the word", 20 "use at least n times", 20 "do not use", 20 "letter fewer than n times".
  - Do the same for the 50 Way 1 rules in the mixed prompts.
  - Done when: I approve the mix, and it is written in `brainstorm.md`.

## Phase 3: Checkers

- [ ] **T08. Paragraph splitter**
  - Who: Claude
  - Write code that cuts an answer into P1 to P10.
  - It reports a missing or badly marked paragraph.
  - Write tests: a correct essay, a missing P7, P marks in bold (`**P3**`), and extra text before P1.
  - Done when: all tests pass.

- [ ] **T09. Way 1 checkers**
  - Who: Claude
  - Write 4 checkers for the whole essay: word used, word used at least n times, word not used, and letter fewer than n times.
  - Write 1 pass test and 1 fail test for each checker.
  - Done when: all tests pass.

- [ ] **T10. Way 2 checkers, part 1 (12 types from IFEval ideas)**
  - Who: Claude
  - Write 12 checkers that check one paragraph: sentences, words, first word, placeholders, bullet points, highlights, end phrase, quotation marks, capital words, all capitals, all lowercase and no commas.
  - Write 1 pass test and 1 fail test for each checker.
  - Done when: all tests pass.

- [ ] **T11. Way 2 checkers, part 2 (my 4 ideas)**
  - Who: Claude
  - Write 4 checkers: no double letters, second or first person, ratio between 2 paragraphs, and number format.
  - Write 1 pass test and 1 fail test for each checker.
  - Done when: all tests pass.

- [ ] **T12. Edge cases**
  - Who: Claude
  - Test every checker on an empty answer, a cut-off answer and an answer with markdown.
  - Done when: no checker crashes, and every result is pass or fail.

## Phase 4: Fairness

- [ ] **T13. Clash list**
  - Who: Claude makes, I review.
  - List the Way 2 types that cannot be in the same paragraph. Example: "all capitals" and "all lowercase".
  - Done when: I approve the list.

- [ ] **T14. Settings check**
  - Who: Claude
  - Write `ok()`. It throws away a prompt whose numbers or words cannot all be true.
  - Examples: a word that must be used and also must not be used, or a ratio that clashes with a word limit.
  - Done when: the tests for each rule pass.

- [ ] **T15. Perfect-answer builder**
  - Who: Claude
  - Write code that writes a perfect essay for any prompt. It follows all 100 rules.
  - If even this essay fails a check, the prompt is impossible.
  - Done when: it builds a passing essay for 1,000 random test prompts, or it finds the impossible ones so T14 can fix them.

## Phase 5: Dataset

- [ ] **T16. Prompt builder**
  - Who: Claude
  - Write the code that builds one prompt: the topic, the P1 to P10 rule, and 100 shuffled, numbered rules.
  - It builds 3 kinds: Way 1 only, Way 2 only (10 rules for each paragraph), and mixed (50 and 50).
  - Done when: it builds one prompt of each kind.

- [ ] **T17. Build the 300 prompts**
  - Who: Claude
  - Build `datasets/benchmark.jsonl` with a fixed seed:
    - Prompts 1 to 100: Way 1 only.
    - Prompts 101 to 200: Way 2 only.
    - Prompts 201 to 300: mixed.
  - Each of the 100 topics appears once in each group.
  - Done when: the perfect-answer test passes all 300, and a rerun gives the same file.

- [ ] **T18. Read the prompts by hand**
  - Who: me, with Claude
  - Read 3 prompts from each group.
  - Check that they are clear, fair and in good English.
  - Done when: I approve them.

## Phase 6: Pilot run

- [ ] **T19. Model check**
  - Who: Claude
  - For each of the 7 models, check on OpenRouter:
    - it is available and a provider answers (no error 429),
    - its weights are open,
    - its total size and active size,
    - thinking can be turned off,
    - its price.
  - Done when: a table of the 7 models is saved, and any problem model is reported to me.

- [ ] **T20. Small test run**
  - Who: Claude runs, I review.
  - Send 6 prompts (2 from each group) to the smallest and the largest model.
  - Check: answer length, cut-off answers, empty answers, the P1 to P10 marks, the cost and the time.
  - Done when: I approve the settings for the full run.

- [ ] **T21. Fix problems from the test run**
  - Who: Claude
  - Fix what T20 found. Example: raise the token limit, or fix the splitter for a new kind of P mark.
  - Done when: the T20 prompts run again with no problems.

## Phase 7: Full run

- [ ] **T22. Run all 7 models**
  - Who: Claude starts it, after my approval.
  - Send all 300 prompts to all 7 models: 2,100 answers.
  - Save the answers in `responses/`, one file for each model.
  - The run can stop and resume without losing answers.
  - Done when: every model has 300 answers.

- [ ] **T23. Cut-off and empty answers**
  - Who: Claude
  - Find every cut-off or empty answer.
  - Ask again with a higher token limit. Replace the old answer, do not add a new line.
  - Done when: each model file has exactly 300 answers, and none is cut off.

## Phase 8: Scoring and analysis

- [ ] **T24. Score every instruction**
  - Who: Claude
  - Check every answer with the checkers. Write 1 row for each instruction: 2,100 answers × 100 = 210,000 rows in `scores/`.
  - Done when: the row count is right, and a hand check of 2 answers agrees with the code.

- [ ] **T25. Structure report**
  - Who: Claude
  - Count how often each model breaks the P1 to P10 structure.
  - Done when: the table is saved in `results/`.

- [ ] **T26. Main analyses**
  - Who: Claude
  - Save each result as a CSV in `results/`:
    1. Share of instructions followed, for each model.
    2. Way 1 against Way 2 against mixed.
    3. Share followed for each instruction type.
    4. Position: start, middle and end of the list of 100.
    5. Paragraph: P1 to P10.
    6. Model size: total size and active size.
  - Done when: all 6 tables are saved, and their main numbers are written in `results/summary.md`.

- [ ] **T27. Figures**
  - Who: Claude
  - Draw a figure for each analysis in `figures/`.
  - Done when: I approve the figures.

## Phase 9: Write-up

- [ ] **T28. Report**
  - Who: Claude writes, I review.
  - Write `report.md`: the design, the dataset, the run, the results and the limits.
  - Check every number against the files in `results/`.
  - Done when: I approve the report.

- [ ] **T29. README**
  - Who: Claude writes, I review.
  - Write `README.md`: what the benchmark is, the main result and how to run it.
  - Done when: I approve the README.

- [ ] **T30. Release**
  - Who: Claude, after my approval.
  - Commit and push the dataset, code and results to GitHub.
  - Done when: the files are on GitHub.
