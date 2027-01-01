# Plan: Instruction Following Benchmark

300 prompts. Each prompt asks for a 10-paragraph expository essay with 100 instructions. 6 open models and 3 closed models answer every prompt. I measure the share of instructions each model follows.

Each task has:
- **summary:** what the task is supposed to do.
- **done when:** how I know the task is finished.
- **outcome:** what was done: files made, commands run and results. Filled in when the task is done.

## Workflow

1. **Setup:** folders and settings.
2. **Inputs:** topics, word list, instruction wording and number ranges.
3. **Checkers:** code that checks each instruction as pass or fail.
4. **Fairness:** clash rules and the settings check.
5. **Dataset:** prompt builder, perfect-answer test and the 300 prompts.
6. **Pilot run:** check the models on a few prompts.
7. **Full run:** 6 open models × 300 prompts. Nemotron 3 Nano was dropped in T23. Then 3 closed models × 300 prompts, with their default settings (T24 and T25).
8. **Scoring and analysis:** scores, tables and figures.
9. **Write-up:** report, README and release.

## Phase 1: Setup

- [x] **T01. Folder and settings**
  - **summary:** Make the folders `datasets/`, `responses/`, `scores/`, `results/` and `figures/`. Write `t01_config.py`: folder paths, the 7 models, seed, token limit 8,192, temperature 0 and a cost limit of $20. The run stops if it reaches this limit.
  - **done when:** `t01_config.py` imports without errors.
  - **outcome:** Made the 5 folders, each with an empty `.gitkeep` (Git does not save empty folders). Wrote `t01_config.py` in 3 parts: folder paths that start from `HERE = Path(__file__).parent`, so the code works from any folder; the 7 models with family, total size and active size; and the settings `SEED = 0`, `MAX_TOKENS = 8192`, `TEMPERATURE = 0`, `MAX_COST = 20`. Test: `python -c "import t01_config"` loaded 7 models, and the folders exist.

- [x] **T02. OpenRouter caller**
  - **summary:** Copy the working caller from `bench/generate.py` into `benchmark/` and cut it down to what this benchmark needs. Save with each answer: the provider name, `finish_reason` and the token counts. T26 needs `finish_reason` to find cut-off answers. Do not fix a provider. OpenRouter chooses it.
  - **done when:** one test request to 1 model returns an answer with these fields.
  - **outcome:** Wrote `t02_caller.py` with 1 function, `ask(model_id, prompt, max_tokens, reasoning)`. Reused from `bench/generate.py`: 8 tries with waits up to 60 seconds, a saved `api_error` record instead of a silent skip, and the labels `ok`, `empty` and `cut_off`. New: `provider`, `prompt_tokens`, `answer_tokens` and `thinking_tokens`. Test: `python t02_caller.py` sent "Name 3 colours" to Qwen 3.5 9B. Answer "Red, blue, and green.", `finish_reason` stop, provider PrimeIntellect, 0 thinking tokens, cost $0.000003.

- [x] **T03. Model check**
  - **summary:** For each of the 7 models, check on OpenRouter: it is available and a provider answers (no error 429), its weights are open, its total size and active size, thinking can be turned off, and its price. If a model cannot turn thinking off, keep it with thinking on. Mark it in the table, and give it a higher token limit, because thinking uses the same limit as the answer.
  - **done when:** a table of the 7 models is saved, and any problem model is reported to me.
  - **outcome:** All 7 models passed. Read OpenRouter's model list and the Hugging Face page of each model: all 7 have public weights (not gated), and the table has their licenses, sizes and prices. Wrote `t03_check_models.py`: it sends 1 short question ("A farmer has 17 sheep. All but 9 run away. How many are left?") to each model 3 times, with the default setting, `{"enabled": False}` and `{"effort": "none"}`. All 21 calls answered "9", with no errors. 6 of 7 models think by default (only Qwen 3.5 9B does not). `{"enabled": False}` turned thinking off for all 7. So I added `REASONING = {"enabled": False}` to `t01_config.py`, and `ask()` now sends it by default. No model needs the "keep thinking on" rule. Files: `results/t03_models.md` (table and summary) and `results/t03_model_check.jsonl` (the 21 answers). Cost $0.0027.

## Phase 2: Inputs

- [x] **T04. 100 topics**
  - **summary:** Write `t04_topics.py` with 100 expository topics in areas such as science, history, nature, technology, daily life and food. Rules: no repeats, nothing sensitive, every topic fits 10 paragraphs.
  - **done when:** I approve the list.
  - **outcome:** Wrote `t04_topics.py`: 10 areas × 10 topics (science, nature and animals, history and inventions, technology, daily life, food and cooking, earth and space, the human body, arts and culture, transport and cities). Each topic finishes the sentence "Write an essay that explains ...". Replaced "how honey is collected and sold", because it was too close to "how bees make honey", with "how olive oil is made". Check: 100 topics, 100 unique. I approved the list.

- [x] **T05. Word list for Way 1**
  - **summary:** Write `t05_words.py` with 800 common English nouns. Remove words with double letters, words that are numbers, and words that look like the P1 to P10 marks.
  - **done when:** I approve the list.
  - **outcome:** Wrote `t05_words.py`: `RAW` (nouns written by hand, in groups such as animals, food, home and tools), `BANNED` (10 words that sound like instruction words, for example "page" and "question"), `has_double()`, and the final `WORDS` list, which removes double-letter words, banned words and repeats. The first version had 671 words. I asked for 800, so 3 more groups were added and 6 unclear words were removed (date, token, invoice, contract, license, visa). "harbor" was removed to keep only "harbour". Checks: 800 words, 0 double letters, 0 banned, all plain lowercase. `plan.md` and `brainstorm.md` changed from "about 1,000" to "800". I approved the list.

- [x] **T06. Wording of each instruction type**
  - **summary:** Write one fixed sentence for each of the 19 types: 4 Way 1 types and 15 Way 2 types. Example: "P7 has fewer than {n} words."
  - **done when:** I approve all 19 sentences.
  - **outcome:** Wrote `t06_wording.py`: `FRAME` (the start of every prompt: topic, 10 paragraphs, the marks P1: to P10:), `WAY1` (4 sentences) and `WAY2` (16 sentences, because "person" has 2 versions: first and second person). 3 choices: "exact word", so "rivers" does not count for "river"; bullets start with "- ", so they cannot mix with highlights in \*; and sentences and words can be "at least" or "fewer than". I approved the sentences.

- [x] **T07. Early check: P marks and token limit**
  - **summary:** Write 1 prompt by hand with 100 rules, in the wording from T06. Send it to the smallest and the largest model. Check 1: the answer keeps the P1 to P10 marks. Check 2: the answer is not cut off at 8,192 tokens. Record how many tokens it used.
  - **done when:** both checks pass, or I approve a change to the P mark format or the token limit.
  - **outcome:** Wrote `t07_early_check.py`: it builds 1 rough mixed prompt (50 Way 1 + 50 Way 2 rules, 5 for each paragraph, topic "how rainbows form") and sends it to Qwen 3.5 9B and Nemotron 3 Ultra. Both checks passed. Both models kept P1 to P10 in order. Answers used 260 and 391 tokens, so none was cut off, and the limit stays at 8,192. Both wrote very short paragraphs. Nemotron wrote some text about the rules inside the essay. Files: `results/t07_early_check.jsonl` (prompt and answers) and `results/t07_early_check.md` (summary). Cost $0.002.

- [x] **T08. Number ranges**
  - **summary:** For each type with a number, choose the range the code can pick from. Each range must not be too tight (impossible) or too loose (free).
  - **done when:** I approve all ranges.
  - **outcome:** Wrote `t08_ranges.py`. Way 1: word at least n times, n = 2 to 4. Letter fewer than n times, n = 5 to 15, with the rare letters j, q, x and z only. Way 2: sentences at least 2 to 4 or fewer than 5 to 8; words at least 40 to 100 or fewer than 120 to 200; placeholders 1 to 3; bullets 2 to 4; highlights 1 to 3; capital words 2 to 5; numbers 2 to 4. "At least" and "fewer than" have the same chance. Fixed choices: 10 first words and 5 end phrases, checked for no double letters and no commas. The longest essay is about 2,000 words, well under the token limit. I approved the ranges.

- [x] **T09. Mix of the Way 1 types**
  - **summary:** Decide how many of the 4 Way 1 types go into one prompt, for the 100 rules in Way 1 prompts and for the 50 Way 1 rules in the mixed prompts. There are only 4 letters, so a prompt has at most 4 letter rules.
  - **done when:** I approve the mix, and it is written in `brainstorm.md`.
  - **outcome:** Way 1 only: 60 "use the word", 20 "use the word at least n times", 16 "do not use the word" and 4 "letter fewer than n times". Mixed: 30, 10, 8 and 2, which is exactly half, with the letters rounded. "Do not use" is kept small, because random nouns are almost never used by chance, so these rules are nearly free passes. Each Way 1 prompt uses 96 different words. Written in `brainstorm.md` and in `t08_ranges.py` as `MIX_WAY1_ONLY` and `MIX_MIXED`. I approved the mix.

## Phase 3: Checkers

- [x] **T10. Paragraph splitter**
  - **summary:** Write code that cuts an answer into P1 to P10. It reports a missing or badly marked paragraph. Write tests: a correct essay, a missing P7, P marks in bold (`**P3**`), and extra text before P1.
  - **done when:** all tests pass.
  - **outcome:** Wrote `t10_paragraphs.py` with 1 function, `split(answer)`. It finds marks at the start of a line (`P3:`, `**P3:**`, `## P3:` or `p3:`) and cuts the text from each mark to the next. It returns the paragraphs as `{number: text}` and the list of missing numbers. If a number comes twice, it keeps the first. Text before P1 is in no paragraph. The 4 tests are at the bottom of `t10_paragraphs.py`, under `if __name__ == "__main__":`, so `python t10_paragraphs.py` runs them and an import does not. All 4 passed, and the result is pasted as comments at the end of the file. Also tried `split()` on the 2 real answers from T07: both gave P1 to P10 with nothing missing.

- [x] **T11. Way 1 checkers**
  - **summary:** Write 4 checkers for the whole essay: word used, word used at least n times, word not used, and letter fewer than n times. They check the whole answer, including any text before P1 or after P10. Word checks ignore upper and lower case. "RIVER" counts for "Use the word *river*". Write 1 pass test and 1 fail test for each checker.
  - **done when:** all tests pass.
  - **outcome:** Wrote `t11_way1.py`: a helper `count_word()` that counts the exact word (case ignored, and "rivers" does not count for "river"), and the 4 checkers `word_use()`, `word_count()`, `word_ban()` and `letter_count()`. Each one returns True (pass) or False (fail). The 8 tests are at the bottom, and all use 1 short fake text. I ran `python t11_way1.py`: all 8 passed, and I pasted the result at the end of the file. Note: an empty answer passes `word_ban`, so the scorer must fail every rule for an empty answer (T14).

- [x] **T12. Way 2 checkers, part 1 (12 types from IFEval ideas)**
  - **summary:** Write 12 checkers that check one paragraph: sentences, words, first word, placeholders, bullet points, highlights, end phrase, quotation marks, capital words, all capitals, all lowercase and no commas. Write 1 pass test and 1 fail test for each checker.
  - **done when:** all tests pass.
  - **outcome:** Wrote `t12_way2.py` with a helper `relation_ok()` for "at least" and "fewer than", and the 12 checkers. Each one gets 1 paragraph from `split()` and returns True or False. 3 choices: `end_phrase` allows a last `.` `!` `?` quote or star after the phrase; `capital_words` does not count 1-letter words like "I"; `first_word` skips quotes or stars before the word. The 24 tests are at the bottom. I ran `python t12_way2.py`: all 24 passed, and I pasted the result at the end of the file.

- [x] **T13. Way 2 checkers, part 2 (my 3 ideas)**
  - **summary:** Write 3 checkers: no double letters, second or first person, and number format. Write 1 pass test and 1 fail test for each checker.
  - **done when:** all tests pass.
  - **outcome:** Added 4 functions to `t12_way2.py`, because "person" has 2 versions: `no_double_letters()` (fails if any letter comes twice in a row), `first_person()` (needs "I" or "we", and no "you"), `second_person()` (needs "you", and none of "I", "me", "my", "we", "us" or "our") and `number_format()`. `number_format()` counts digits and the number words zero to nine. It fails on a digit below 10 (for example 3) or a number word for 10 and above (for example twelve). Added 8 tests. Ran `python t12_way2.py`: all 32 tests passed (24 from T12 and 8 new), and the result is pasted at the end of the file. Note: "one" as a word, as in "one of them", counts as a number.

- [x] **T14. Edge cases**
  - **summary:** Test every checker on an empty answer, a cut-off answer and an answer with markdown.
  - **done when:** no checker crashes, and every result is pass or fail.
  - **outcome:** Wrote `t14_edge_cases.py`. It runs the splitter, the 4 Way 1 checkers and the 16 Way 2 checkers on 6 answers: no text (None), an empty text, an essay cut off in P6, an essay with markdown (headings, `**P2:**`, bold words, `*` bullets), and the 2 real answers from T07. I ran `python t14_edge_cases.py`, and it saved `results/t14_edge_cases.md`. Result: 0 problems. No checker crashed, and every result was True or False. The splitter found the right paragraphs: P1 to P6 in the cut-off answer, and P1 to P3 in the markdown answer, also with `## P1:` and `**P2:**`. 4 checkers pass on an empty text (free passes): `word_ban`, `letter_count`, `no_commas` and `no_double_letters`. So the scorer (T27) must fail every rule of an empty answer, and every Way 2 rule of a missing paragraph.

## Phase 4: Fairness

- [x] **T15. Clash list**
  - **summary:** List the Way 2 types that cannot be in the same paragraph. Example: "all capitals" and "all lowercase".
  - **done when:** I approve the list.
  - **outcome:** Wrote `t15_clash.py`. All 16 Way 2 types were looked at in pairs (120 pairs). Every pair and its reason is in `results/t15_pairs.md`: 4 clash, 2 can clash only with some words or numbers (sentences + words, and end_phrase + second_person, because the phrase "now we know why" has "we"), and 114 do not clash. The 4 that clash: all_capitals + all_lowercase, all_lowercase + capital_words, first_person + second_person, and quotes + bullets. `clashes(a, b)` returns True for these pairs, and also when a and b are the same type. Not clashes: quotes + first_word and quotes + end_phrase, because the checkers in `t12_way2.py` skip the quote marks. Clashes that depend on words or numbers are left for T16. 

- [x] **T16. Settings check**
  - **summary:** Write `ok()`. It throws away a prompt whose numbers or words cannot all be true. Examples: a word that must be used and also must not be used, or a word limit that is too small for the other rules in the same paragraph. It also throws away a "do not use" word that is in the topic. Example: "Do not use the word *honey*" in an essay on how bees make honey.
  - **done when:** the tests for each rule pass.
  - **outcome:** Wrote `t16_allclashes.py` with `ok(topic, rules)`. It returns True, or False and the reason. It sets the rule format that T17 will use: 1 rule = 1 dictionary, for example `{"type": "words", "p": 3, "relation": "at least", "n": 80}`. 6 checks: (1) same word used and banned; (2) banned word in the topic; (3) a letter limit broken by the required words, first words and end phrases; (4) a banned word inside a first word or end phrase; (5) a first word or end phrase that breaks a person rule, for example "now we know why" in a second person paragraph (found in T15); (6) sentence and word numbers that need fewer than 3 or more than 40 words per sentence. Check 6 never triggers with the T08 ranges (worst case 25 words per sentence), so it is a safety net. 12 tests, written by hand: 1 pass and 1 fail for each check. Ran `python t16_allclashes.py`: all 12 passed, and the result is pasted at the end of the file.

## Phase 5: Dataset

- [x] **T17. Prompt builder**
  - **summary:** Write the code that builds one prompt: the topic, the P1 to P10 rule, and 100 shuffled, numbered rules. It builds 3 kinds: Way 1 only, Way 2 only (10 rules for each paragraph), and mixed (50 Way 1 rules, and 50 Way 2 rules with 5 for each paragraph).
  - **done when:** it builds one prompt of each kind.
  - **outcome:** T17 and T18 were swapped, because the perfect-answer test needs prompts to test. Wrote `t17_builder.py` with `build(key, kind, topic, rng)`. It picks the rules (Way 1: 96 different words from `t05_words.py` and the letters; Way 2: types for each paragraph that do not clash in `t15_clash.py`, with "person" as 1 type that becomes first or second person), fills in the values from `t08_ranges.py`, checks the prompt with `ok()` from T16 and makes it again if it fails, then shuffles and numbers the 100 rules. It returns the prompt text and the rules in the same order, for the position study. The test at the bottom builds 1 prompt of each kind with `random.Random(0)` and checks the counts. I ran `python t17_builder.py`: way1 = 100 Way 1 rules; way2 = 10 rules for each paragraph; mixed = 50 Way 1 rules and 5 Way 2 rules for each paragraph. A second run gave the same prompts. The 3 prompts are in `results/t17_sample_prompts.md`, and I read and approved them. The result is pasted at the end of the file.

- [x] **T18. Perfect-answer builder**
  - **summary:** Write code that writes a perfect essay for any prompt. It follows all 100 rules. If even this essay fails a check, the prompt is impossible.
  - **done when:** it builds a passing essay for 1,000 random test prompts made by the T17 builder, or it finds the impossible ones so T16 can fix them.
  - **outcome:** Wrote `t18_perfect.py`. `check_rule(rule, answer)` grades 1 rule with the checkers. An empty answer or a missing paragraph fails (T14). T27 can reuse it. `perfect(prompt)` writes the essay in simple, readable sentences (agreed with me, so reviewers can follow it), from fixed text pieces, for example "this part is about a few things". A safety check makes sure no piece has double letters, j/q/x/z, a word from the word list or a pronoun. It caught 2 of my own mistakes on the first runs: "all" (double l) and "can" (in the word list). I fixed them. I ran `python t18_perfect.py` on 1,000 test prompts (`random.Random(1)`): all 1,000 passed all 100 rules (way1 334, way2 333, mixed 333), 0 failed rules, in about 4 seconds. So T15 and T16 left no impossible prompt. Files: `results/t18_perfect.md` (summary and 3 sample essays with a table of all 100 rules) and `results/t18_test_prompts.jsonl` (all 1,000 prompts, rules, essays and results, 12.6 MB). The result is pasted at the end of the file.

- [x] **T19. Build the 300 prompts**
  - **summary:** Build `datasets/benchmark.jsonl` with a fixed seed. Prompts 1 to 100: Way 1 only. Prompts 101 to 200: Way 2 only. Prompts 201 to 300: mixed. Each of the 100 topics appears once in each group.
  - **done when:** the perfect-answer test passes all 300, and a rerun gives the same file.
  - **outcome:** Wrote `t19_dataset.py`. `make_all()` builds the 300 prompts in order with the T17 builder and 1 random generator, `random.Random(SEED)` with `SEED = 0`. Topic n is in prompts n, 100 + n and 200 + n. Keys are 1 to 300. I ran `python t19_dataset.py` (about 2 seconds) and it saved `datasets/benchmark.jsonl` (300 lines, 3.0 MB). All 3 checks passed: the perfect-answer test passed 300 of 300 prompts, with 0 failed rules; a second build in memory gave exactly the same prompts; and the counts were way1 100, way2 100 and mixed 100, with every topic once in each group. The summary prints in the terminal only, and the result is pasted at the end of the file.

- [x] **T20. Read the prompts by hand**
  - **summary:** Read 3 prompts from each group. Check that they are clear, fair and in good English.
  - **done when:** I approve them.
  - **outcome:** 300 prompts approved by me and claude

## Phase 6: Pilot run

- [x] **T21. Small test run**
  - **summary:** Send 6 prompts (2 from each group) to the smallest and the largest model. Check: answer length, cut-off answers, empty answers, the P1 to P10 marks, the cost and the time.
  - **done when:** I approve the settings for the full run.
  - **outcome:** Wrote `t21_test_run.py`. It sent prompts 1, 2, 101, 102, 201 and 202 to Qwen 3.5 9B and Nemotron 3 Ultra (12 calls). Every answer is in `results/t21_test_run.jsonl`. I ran `python t21_test_run.py`: 12 of 12 answered, with 0 empty answers and 0 API errors, in 91 seconds, for $0.017. 2 problems: (1) P marks: Nemotron put a quote before the mark 4 times, for example `"P3:`, so the splitter missed those paragraphs. Once, P1 had no mark at all. (2) Loops: 3 of the 6 Qwen 9B answers repeated the same words until the 8,192-token limit, for example "a panther and a panther and a panther". The longest normal answer used 1,993 tokens. My decisions (written in T22, T26 and T28): accept a quote before the mark; strict, so text with no mark is a missing paragraph; keep loops as real failures. I approved the settings for the full run: temperature 0, thinking off, token limit 8,192. The result is pasted at the end of the file.

- [x] **T22. Fix problems from the test run**
  - **summary:** Fix what T21 found. Example: raise the token limit, or fix the splitter for a new kind of P mark. Decided after T21:
    - The splitter accepts a quote before the mark, for example `"P3:`, and moves the quote into the paragraph. So the quotes rule is checked fairly.
    - Strict: text with no mark, for example before P2, does not count as P1. That paragraph is missing, and all its rules fail.
    - Loops are kept: an answer that repeats the same words until the token limit is a real failure. It is scored as it is. A higher limit does not help, because temperature 0 gives the same loop again.
  - **done when:** the T21 prompts run again with no problems.
  - **outcome:** Changed `t10_paragraphs.py` (I wrote the first part, Claude finished it): `MARK` now also accepts 1 quote before the mark, for example `"P3:`, and saves it as group 1. The number is now group 2. `split()` puts the quote back at the start of the paragraph, so `"P3: I SEE IT."` becomes `"I SEE IT."`. Added test 5 for this. `python t10_paragraphs.py`: all 5 tests passed. `t14_edge_cases.py` (0 problems) and `t18_perfect.py` (1,000 of 1,000 passed) still pass. Instead of paying for the T21 calls again, the 12 saved T21 answers were scored again with the new splitter, which costs nothing. The new scores are in lines 14 to 25 of `results/t21_test_run.jsonl`, after the 12 answers, so the old and new scores can be compared. Only Nemotron's prompts 201 and 202 changed. Prompt 201: missing paragraphs went from P1, P3, P5 and P6 to P1 and P5, and rules followed from 68 to 78. Prompt 202: missing went from P1, P2, P4, P6, P8 and P9 to P4, P6, P8 and P9, and rules followed from 28 to 34. The paragraphs still missing truly have no mark, for example P4 of prompt 202 starts with "first magnets create fields...". So they stay missing, as decided (strict). Loops need no code change: they are kept as they are.

## Phase 7: Full run

- [x] **T23. Run all 6 models**
  - **summary:** Send all 300 prompts to all 7 models: 2,100 answers. Save the answers in `responses/`, one file for each model. The run can stop and resume without losing answers.
  - **done when:** every model has 300 answers.
  - **outcome:** 6 models have 300 of 300 answers each: 1,800 answers in all. Nemotron 3 Nano was dropped: OpenRouter says "no provider serves this model anymore". It worked in T03, and its run was stopped after prompt 1 failed 8 times, at $0. Its file was deleted, and I removed it from `t01_config.py`. Wrote `t23_run.py`: it resumes, skips done prompts, tries api_error prompts again, and stops at $20 for all models. All 6 models: 0 empty answers, 0 errors, 0 thinking tokens. Cut off at 8,192 tokens: Qwen 3.5 9B 112, 27B 76, 122B 7, 397B 4, Nemotron 3 Super 24, Ultra 8. All cut-offs are kept as failures and scored as written. Total cost $4.61. Notes for each model, with loops and missing P marks, are in `rough_report.md`.

- [x] **T24. Check the 3 GPT models**
  - **summary:** Like T03, for 3 closed models: GPT-6.2 Sol (`openai/gpt-6.2-sol`), GPT-6 Luna (`openai/gpt-6-luna`) and GPT-6.3 Astra (`openai/gpt-6.3-astra`). Check which temperature and thinking settings each model accepts. Send 3 real prompts to each model with the default setting, to see how many thinking tokens it uses, and pick the token limit for T25. Cost limit raised from $20 to $50.
  - **done when:** the settings and the token limit for T25 are decided, and any problem model is reported to me.
  - **outcome:**
    - Wrote `t24_gpt_check.py`: 1 short question and prompts 1, 101 and 201 for each GPT model. 27 calls, $0.24, saved in `results/t24_gpt_check.jsonl`.
    - Temperature 0 is not allowed. The thinking levels were not truly tested, because they were sent with temperature 0.
    - Default settings work. No answer was cut off. The largest answer was 4,624 tokens, thinking included (Luna, prompt 201).
    - Decided: 1 run with default settings and a 16,384-token limit.

- [x] **T25. Run the 3 GPT models**
  - **summary:** Like T23: send all 300 prompts to each GPT model with its default settings: no temperature and no thinking setting, token limit 16,384 (T24). 3 models × 300 prompts = 900 answers. Save the answers in `responses/`, one file for each model. Add notes for each model to `rough_report.md`. In the report, say that the open models had thinking off and 8,192 tokens, and the GPT models had thinking on and 16,384 tokens.
  - **done when:** every GPT model has 300 answers.
  - **outcome:**
    - Changed `t02_caller.py` (temperature None = not sent) and `t23_run.py` (GPT models: no temperature, no thinking setting, 16,384 tokens). 
    - All 3 models have 300 of 300 answers: 900 in all. 0 API errors and 0 cut-offs.
    - GPT-6 Luna: 299 ok, 1 empty (prompt 259, provider error). 32 answers are refusals: Luna said the rules contradict each other (for example, a capital-letter paragraph that must start with the lowercase word "meanwhile"). Cost $0.78.
    - GPT-6.2 Sol: 300 ok, no refusals. Cost $6.73.
    - GPT-6.3 Astra: 300 ok, no refusals. Prompt 142 stopped after P1 and "Wait.". Cost $18.41.
    - Total cost of all runs $30.54.

- [ ] **T26. Cut-off and empty answers**
  - **summary:** Find every cut-off or empty answer. Ask again with a higher token limit. Replace the old answer, do not add a new line. A cut-off answer that is a loop (T21) is kept as it is, and it is not asked again. Decided after the Qwen 3.5 9B run (T23): every answer that hits the 8,192-token limit is kept and scored as written, as a failure. In that run, all 112 cut-off answers were stuck: 82 loops, the rest runaway lists (for example counting "14900 14910 14920...") or restarts. Prompt 98 wrote a full essay, then "Let's try again", and then got stuck. A normal answer to these prompts never needs 8,192 tokens (about 6,000 words).
  - **done when:** each model file has exactly 300 answers, and every cut-off answer is a stuck answer that is kept as written.
  - **outcome:**

## Phase 8: Scoring and analysis

- [ ] **T27. Score every instruction**
  - **summary:** Check every answer with the checkers. Write 1 row for each instruction: 2,700 answers × 100 = 270,000 rows in `scores/`. An empty answer fails every rule, and a missing paragraph fails all its Way 2 rules, because 4 checkers pass on an empty text (T14).
  - **done when:** the row count is right, and a hand check of 2 answers agrees with the code.
  - **outcome:**

- [ ] **T28. Structure report**
  - **summary:** Count how often each model breaks the P1 to P10 structure, and how often it gets stuck in a loop.
  - **done when:** the table is saved in `results/`.
  - **outcome:**

- [ ] **T29. Main analyses**
  - **summary:** Give every share a 95% confidence interval, so a reader can tell a real difference from luck. Save each result as a CSV in `results/`:
    1. Share of instructions followed, for each model.
    2. Way 1 against Way 2 against mixed.
    3. Share followed for each instruction type.
    4. Position: start, middle and end of the list of 100.
    5. Paragraph: P1 to P10.
    6. Model size: total size and active size. Only the 6 open models. The 3 GPT models are left out, because OpenAI does not publish their sizes.
  - **done when:** all 6 tables are saved, and their main numbers are written in `results/summary.md`.
  - **outcome:**

- [ ] **T30. Figures**
  - **summary:** Draw a figure for each analysis in `figures/`.
  - **done when:** I approve the figures.
  - **outcome:**

## Phase 9: Write-up

- [ ] **T31. Report**
  - **summary:** Write `report.md`: the design, the dataset, the run, the results and the limits. Check every number against the files in `results/`. One limit to include: a model can write notes inside its answer, for example a list of the required and forbidden words (Qwen 3.5 9B, prompt 98). Way 1 checks the whole answer, so such a list passes "use the word X" and fails "do not use the word X".
  - **done when:** I approve the report.
  - **outcome:**

- [ ] **T32. README**
  - **summary:** Write `README.md`: what the benchmark is, the main result and how to run it.
  - **done when:** I approve the README.
  - **outcome:**

- [ ] **T33. Release**
  - **summary:** Commit and push the dataset, code and results to GitHub.
  - **done when:** the files are on GitHub.
  - **outcome:**
