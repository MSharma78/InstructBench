# Plan: Instruction Following Benchmark

300 prompts. Each prompt asks for a 10-paragraph expository essay with 100 instructions. 7 open models answer every prompt. I measure the share of instructions each model follows.

## Workflow

1. **Setup:** folders and settings.
2. **Inputs:** topics, word list, instruction wording and number ranges.
3. **Checkers:** code that checks each instruction as pass or fail.
4. **Fairness:** clash rules and the perfect-answer test.
5. **Dataset:** build the 300 prompts.
6. **Pilot run:** check the models on a few prompts.
7. **Full run:** 7 models × 300 prompts.
8. **Scoring and analysis:** scores, tables and figures.
9. **Write-up:** report, README and release.

## Phase 1: Setup

- [ ] **T01. Folder and settings**
  - Make the folders `datasets/`, `responses/`, `scores/`, `results/` and `figures/`.
  - Write `config.py`: folder paths, the 7 models, seed, token limit 8,192, temperature 0 and a cost limit of $20. The run stops if it reaches this limit.
  - Done when: `config.py` imports without errors.

- [ ] **T02. OpenRouter caller**
  - Copy the working caller from `bench/generate.py` into `benchmark/` and cut it down to what this benchmark needs.
  - Save with each answer: the provider name, `finish_reason` and the token counts. T24 needs `finish_reason` to find cut-off answers.
  - Do not fix a provider. OpenRouter chooses it.
  - Done when: one test request to 1 model returns an answer with these fields.

- [ ] **T03. Model check**
  - For each of the 7 models, check on OpenRouter:
    - it is available and a provider answers (no error 429),
    - its weights are open,
    - its total size and active size,
    - thinking can be turned off,
    - its price.
  - If a model cannot turn thinking off, keep it with thinking on. Mark it in the table, and give it a higher token limit, because thinking uses the same limit as the answer.
  - Done when: a table of the 7 models is saved, and any problem model is reported to me.

## Phase 2: Inputs

- [ ] **T04. 100 topics**
  - Write `topics.py` with 100 expository topics in areas such as science, history, nature, technology, daily life and food.
  - Rules: no repeats, nothing sensitive, every topic fits 10 paragraphs.
  - Done when: I approve the list.

- [ ] **T05. Word list for Way 1**
  - Write `words.py` with about 1,000 common English nouns.
  - Remove words with double letters, words that are numbers, and words that look like the P1 to P10 marks.
  - Done when: I approve the list.

- [ ] **T06. Wording of each instruction type**
  - Write one fixed sentence for each of the 19 types: 4 Way 1 types and 15 Way 2 types.
  - Example: "P7 has fewer than {n} words."
  - Done when: I approve all 19 sentences.

- [ ] **T07. Early check: P marks and token limit**
  - Write 1 prompt by hand with 100 rules, in the wording from T06. Send it to the smallest and the largest model.
  - Check 1: the answer keeps the P1 to P10 marks.
  - Check 2: the answer is not cut off at 8,192 tokens. Record how many tokens it used.
  - Done when: both checks pass, or I approve a change to the P mark format or the token limit.

- [ ] **T08. Number ranges**
  - For each type with a number, choose the range the code can pick from. Example: "fewer than {n} words", with n from 30 to 80.
  - Each range must not be too tight (impossible) or too loose (free).
  - Done when: I approve all ranges.

- [ ] **T09. Mix of the Way 1 types**
  - Decide how many of the 4 Way 1 types go into one prompt. Example: 40 "use the word", 20 "use at least n times", 20 "do not use", 20 "letter fewer than n times".
  - Do the same for the 50 Way 1 rules in the mixed prompts.
  - Done when: I approve the mix, and it is written in `brainstorm.md`.

## Phase 3: Checkers

- [ ] **T10. Paragraph splitter**
  - Write code that cuts an answer into P1 to P10.
  - It reports a missing or badly marked paragraph.
  - Write tests: a correct essay, a missing P7, P marks in bold (`**P3**`), and extra text before P1.
  - Done when: all tests pass.

- [ ] **T11. Way 1 checkers**
  - Write 4 checkers for the whole essay: word used, word used at least n times, word not used, and letter fewer than n times.
  - They check the whole answer, including any text before P1 or after P10.
  - Word checks ignore upper and lower case. "RIVER" counts for "Use the word *river*".
  - Write 1 pass test and 1 fail test for each checker.
  - Done when: all tests pass.

- [ ] **T12. Way 2 checkers, part 1 (12 types from IFEval ideas)**
  - Write 12 checkers that check one paragraph: sentences, words, first word, placeholders, bullet points, highlights, end phrase, quotation marks, capital words, all capitals, all lowercase and no commas.
  - Write 1 pass test and 1 fail test for each checker.
  - Done when: all tests pass.

- [ ] **T13. Way 2 checkers, part 2 (my 3 ideas)**
  - Write 3 checkers: no double letters, second or first person, and number format.
  - Write 1 pass test and 1 fail test for each checker.
  - Done when: all tests pass.

- [ ] **T14. Edge cases**
  - Test every checker on an empty answer, a cut-off answer and an answer with markdown.
  - Done when: no checker crashes, and every result is pass or fail.

## Phase 4: Fairness

- [ ] **T15. Clash list**
  - List the Way 2 types that cannot be in the same paragraph. Example: "all capitals" and "all lowercase".
  - Done when: I approve the list.

- [ ] **T16. Settings check**
  - Write `ok()`. It throws away a prompt whose numbers or words cannot all be true.
  - Examples: a word that must be used and also must not be used, or a word limit that is too small for the other rules in the same paragraph.
  - It also throws away a "do not use" word that is in the topic. Example: "Do not use the word *honey*" in an essay on how bees make honey.
  - Done when: the tests for each rule pass.

- [ ] **T17. Perfect-answer builder**
  - Write code that writes a perfect essay for any prompt. It follows all 100 rules.
  - If even this essay fails a check, the prompt is impossible.
  - Done when: it builds a passing essay for 1,000 random test prompts, or it finds the impossible ones so T16 can fix them.

## Phase 5: Dataset

- [ ] **T18. Prompt builder**
  - Write the code that builds one prompt: the topic, the P1 to P10 rule, and 100 shuffled, numbered rules.
  - It builds 3 kinds: Way 1 only, Way 2 only (10 rules for each paragraph), and mixed (50 Way 1 rules, and 50 Way 2 rules with 5 for each paragraph).
  - Done when: it builds one prompt of each kind.

- [ ] **T19. Build the 300 prompts**
  - Build `datasets/benchmark.jsonl` with a fixed seed:
    - Prompts 1 to 100: Way 1 only.
    - Prompts 101 to 200: Way 2 only.
    - Prompts 201 to 300: mixed.
  - Each of the 100 topics appears once in each group.
  - Done when: the perfect-answer test passes all 300, and a rerun gives the same file.

- [ ] **T20. Read the prompts by hand**
  - Read 3 prompts from each group.
  - Check that they are clear, fair and in good English.
  - Done when: I approve them.

## Phase 6: Pilot run

- [ ] **T21. Small test run**
  - Send 6 prompts (2 from each group) to the smallest and the largest model.
  - Check: answer length, cut-off answers, empty answers, the P1 to P10 marks, the cost and the time.
  - Done when: I approve the settings for the full run.

- [ ] **T22. Fix problems from the test run**
  - Fix what T21 found. Example: raise the token limit, or fix the splitter for a new kind of P mark.
  - Done when: the T21 prompts run again with no problems.

## Phase 7: Full run

- [ ] **T23. Run all 7 models**
  - Send all 300 prompts to all 7 models: 2,100 answers.
  - Save the answers in `responses/`, one file for each model.
  - The run can stop and resume without losing answers.
  - Done when: every model has 300 answers.

- [ ] **T24. Cut-off and empty answers**
  - Find every cut-off or empty answer.
  - Ask again with a higher token limit. Replace the old answer, do not add a new line.
  - Done when: each model file has exactly 300 answers, and none is cut off.

## Phase 8: Scoring and analysis

- [ ] **T25. Score every instruction**
  - Check every answer with the checkers. Write 1 row for each instruction: 2,100 answers × 100 = 210,000 rows in `scores/`.
  - Done when: the row count is right, and a hand check of 2 answers agrees with the code.

- [ ] **T26. Structure report**
  - Count how often each model breaks the P1 to P10 structure.
  - Done when: the table is saved in `results/`.

- [ ] **T27. Main analyses**
  - Give every share a 95% confidence interval, so a reader can tell a real difference from luck.
  - Save each result as a CSV in `results/`:
    1. Share of instructions followed, for each model.
    2. Way 1 against Way 2 against mixed.
    3. Share followed for each instruction type.
    4. Position: start, middle and end of the list of 100.
    5. Paragraph: P1 to P10.
    6. Model size: total size and active size.
  - Done when: all 6 tables are saved, and their main numbers are written in `results/summary.md`.

- [ ] **T28. Figures**
  - Draw a figure for each analysis in `figures/`.
  - Done when: I approve the figures.

## Phase 9: Write-up

- [ ] **T29. Report**
  - Write `report.md`: the design, the dataset, the run, the results and the limits.
  - Check every number against the files in `results/`.
  - Done when: I approve the report.

- [ ] **T30. README**
  - Write `README.md`: what the benchmark is, the main result and how to run it.
  - Done when: I approve the README.

- [ ] **T31. Release**
  - Commit and push the dataset, code and results to GitHub.
  - Done when: the files are on GitHub.
