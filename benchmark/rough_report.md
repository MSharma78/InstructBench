# Rough report: T23 full run

My notes after each model finishes its 300 prompts. These notes are rough, and the real report comes in T30.

Labels:
- ok: the model finished on its own.
- cut_off: the answer hit the 8,192 token limit.
- loop: one 4-word phrase repeats 10 or more times in the last 2,000 characters.

All cut-offs count as failures and are scored as written.

## Qwen 3.5 9B

- **Answers:** 300 of 300. No key is missing or repeated.
- **Labels:** 188 ok, 112 cut off, 0 empty, 0 errors.
- **Cut-offs by kind:** way1 1, way2 49, mixed 62.
- **The 112 cut-offs:**
  - 82 are exact loops.
  - 30 are runaway lists, counting or restarts.
  - 104 stopped before P10.
  - 8 reached P10, and all 8 were stuck there.
  - In prompt 98 the model restarted ("Let's try again") and then looped.
- **Loops that still say ok:** answers 236 and 295 look like loops, but the model stopped on its own before the limit.
- **Thinking:** 0 answers used thinking tokens.
- **Cost:** $0.11.
- **Time:** 48 minutes.
- **Provider:** mostly PrimeIntellect.

## Qwen 3.5 27B

- **Answers:** 300 of 300. No key is missing or repeated.
- **Labels:** 224 ok, 76 cut off, 0 empty, 0 errors.
- **Cut-offs by kind:** way1 7, way2 19, mixed 50.
- **The 76 cut-offs:**
  - 35 are exact loops.
  - 41 are not exact loops. They are probably runaway lists, counting or restarts. I did not read them one by one.
  - 17 reached P10 before the cut.
- **Thinking:** 0 answers used thinking tokens.
- **Cost:** $1.75.
- **Time:** 192 minutes. The cut-off answers are slow.
- **Providers:** Chutes 162, DeepInfra 104, SiliconFlow 23, Alibaba 11.
- **Compared with 9B:**
  - Fewer cut-offs in total: 76 against 112.
  - way2 cut-offs dropped the most, from 49 to 19.
  - way1 cut-offs went up, from 1 to 7.

## Qwen 3.5 122B

- **Answers:** 300 of 300. No key is missing or repeated.
- **Labels:** 293 ok, 7 cut off, 0 empty, 0 errors.
- **Cut-offs by kind:** way1 0, way2 2, mixed 5.
- **The 7 cut-offs:**
  - 2 are exact loops.
  - 5 are not exact loops.
  - 2 reached P10 before the cut.
- **Thinking:** 0 answers used thinking tokens.
- **Cost:** $0.77.
- **Time:** 42 minutes.
- **Provider:** Alibaba served all 300 answers.
- **New pattern, missing P marks:**
  - 29 ok answers have one or more P marks missing. Our strict rule counts those paragraphs as missing.
  - 32 ok answers are very short, under 500 tokens.
  - Example: prompt 300 is 307 tokens of 10 short paragraphs with no P1 to P10 marks.
  - These answers will score low in T26 because the marks are missing, not because of the token limit.
  - To do: count missing P marks for all models in T27.

## Qwen 3.5 397B

- **Answers:** 300 of 300. No key is missing or repeated.
- **Labels:** 296 ok, 4 cut off, 0 empty, 0 errors.
- **Cut-offs by kind:** way1 0, way2 0, mixed 4.
- **The 4 cut-offs:**
  - 1 is an exact loop.
  - 3 are not exact loops.
  - 1 reached P10 before the cut.
- **Thinking:** 0 answers used thinking tokens.
- **Cost:** $1.02.
- **Time:** 38 minutes.
- **Providers:** Parasail 132, DeepInfra 106, StreamLake 62.
- **Missing P marks:**
  - 43 ok answers have one or more P marks missing. For 122B, it was 29.
  - 89 ok answers are very short, under 500 tokens. For 122B, it was 32.
  - The bigger Qwen models stop on their own almost every time, but they skip P marks more often.

## Nemotron 3 Nano

- **Not run.** OpenRouter says: "nvidia/nemotron-3-nano-30b-a3b is no longer available on OpenRouter: no provider serves this model anymore."
- It worked in T03. Providers dropped it after that.
- Prompt 1 failed 8 times, and I stopped the run. Cost $0.
- The file with that 1 api_error line was deleted.
- Left for now. Decide after the other models: drop it, or use a new small Nemotron model in its place.

## Nemotron 3 Super

- **Answers:** 300 of 300. No key is missing or repeated.
- **Labels:** 276 ok, 24 cut off, 0 empty, 0 errors.
- **Cut-offs by kind:** way1 5, way2 4, mixed 15.
- **The 24 cut-offs:**
  - 13 are exact loops.
  - 11 are not exact loops.
  - 14 reached P10 before the cut.
- **Thinking:** 0 answers used thinking tokens.
- **Cost:** $0.24.
- **Time:** 46 minutes.
- **Provider:** DeepInfra served all 300 answers.
- **Missing P marks:**
  - 7 ok answers have one or more P marks missing. This is fewer than the big Qwen models (29 and 43).
  - 41 ok answers are very short, under 500 tokens.

## Nemotron 3 Ultra

- **Answers:** 300 of 300. No key is missing or repeated.
- **Labels:** 292 ok, 8 cut off, 0 empty, 0 errors.
- **Cut-offs by kind:** way1 1, way2 3, mixed 4.
- **The 8 cut-offs:**
  - 3 are exact loops.
  - 5 are not exact loops.
  - 2 reached P10 before the cut.
- **Thinking:** 0 answers used thinking tokens.
- **Cost:** $0.72.
- **Time:** 22 minutes.
- **Providers:** Fireworks 110, BaseTen 93, KT 78, DeepInfra 19.
- **Missing P marks:**
  - 12 ok answers have one or more P marks missing.
  - 81 ok answers are very short, under 500 tokens.

## All models so far

| Model | ok | cut off | loops | ok with P marks missing | ok under 500 tokens | cost | minutes |
|---|---|---|---|---|---|---|---|
| Qwen 3.5 9B | 188 | 112 | 82 | not counted | not counted | $0.11 | 48 |
| Qwen 3.5 27B | 224 | 76 | 35 | not counted | not counted | $1.75 | 192 |
| Qwen 3.5 122B | 293 | 7 | 2 | 29 | 32 | $0.77 | 42 |
| Qwen 3.5 397B | 296 | 4 | 1 | 43 | 89 | $1.02 | 38 |
| Nemotron 3 Nano | not run | | | | | $0 | |
| Nemotron 3 Super | 276 | 24 | 13 | 7 | 41 | $0.24 | 46 |
| Nemotron 3 Ultra | 292 | 8 | 3 | 12 | 81 | $0.72 | 22 |

- Total cost: $4.61 of the $20 limit.
- 0 empty answers, 0 errors and 0 thinking tokens in all 6 models.
- To do: count the missing P marks and short answers for 9B and 27B too.

## Decision on Nano

- Nemotron 3 Nano is dropped. The study has 6 models: 1,800 answers.

## GPT-6 Luna (T25)

Settings: default temperature and thinking (nothing sent), token limit 16,384.

- **Answers:** 300 of 300. No key is missing or repeated.
- **Labels:** 299 ok, 1 empty, 0 cut off, 0 API errors.
- **The empty answer:** prompt 259 (mixed). The finish reason is "error": the provider stopped after 760 thinking tokens and sent no text. It is kept and scored as a failure (not asked again).
- **Thinking:** all 300 answers used thinking. 363 to 14,378 thinking tokens, 3,972 on average. The largest answer was 15,171 tokens in all, close to the 16,384 limit.
- **Cost:** $0.78.
- **Time:** 158 minutes.
- **Provider:** OpenAI served all 300 answers.
- **Refusals (new pattern):**
  - 32 ok answers have no P marks at all. 31 are way2 and 1 is mixed.
  - In these answers Luna wrote no essay. It said the rules contradict each other, for example: "P1 must both start with the lowercase word "meanwhile" and be written entirely in uppercase" (prompt 106), or "P6 must be written entirely in capital letters but must end with the exact lowercase phrase "and that is the key point"" (prompt 133).
  - The rules do not truly clash for our checkers. `first_word` and `end_phrase` ignore case, so "MEANWHILE" passes. The T18 perfect answers pass all 300 prompts.
  - But the wording can be read the way Luna read it: the word is shown in lowercase, and `end_phrase` says "the exact phrase". So this is a wording problem to discuss, not only a model mistake.
  - Pairs involved: `first_word` + `all_capitals`, and `end_phrase` + `all_capitals`.
  - Under our rules these answers score very low: every paragraph is missing.
- **Other missing P marks:** 1 ok answer (prompt 109) has 5 of 10 marks missing.
- **Quick check of prompts 1 to 100 (not saved, real scoring is T26):** 70 to 99 rules followed, 91.7 on average.

## GPT-6.2 Sol (T25)

Settings: default temperature and thinking (nothing sent), token limit 16,384.

- **Answers:** 300 of 300. No key is missing or repeated.
- **Labels:** 300 ok, 0 empty, 0 cut off, 0 API errors.
- **Thinking:** all 300 answers used thinking. 102 to 2,307 thinking tokens, 818 on average. The largest answer was 3,415 tokens in all.
- **Cost:** $6.73. This is about twice my estimate, because of the thinking tokens.
- **Time:** 118 minutes.
- **Provider:** OpenAI served all 300 answers.
- **Missing P marks:** 0. No refusals. On prompt 106, where Luna refused, Sol wrote "MEANWHILE" in capitals and went on.
- **Quick check (not saved, real scoring is T26):**
  - way1: 91 to 100 rules followed, 98.6 on average.
  - way2: 84 to 100, 92.2 on average.
  - mixed: 90 to 100, 96.8 on average.
  - Sol followed all 100 rules in some prompts of each group.

## GPT-6.3 Astra (T25)

Settings: default temperature and thinking (nothing sent), token limit 16,384.

- **Answers:** 300 of 300. No key is missing or repeated.
- **Labels:** 300 ok, 0 empty, 0 cut off, 0 API errors.
- **Thinking:** all 300 answers used thinking, but very little: 16 to 512 thinking tokens, 92 on average. The largest answer was 1,710 tokens in all.
- **Cost:** $18.41.
- **Time:** 153 minutes.
- **Provider:** OpenAI served all 300 answers.
- **Missing P marks:** 1 answer. Prompt 142 (way2) is only 29 tokens of text: P1 and then "Wait." The model stopped on its own (finish reason "stop"). It scored 4 of 100.
- **No refusals:** like Sol, Astra wrote the capital-letter paragraphs with "MEANWHILE" and went on.
- **Quick check (not saved, real scoring is T26):**
  - way1: 96 to 100 rules followed, 99.7 on average. 79 prompts got all 100.
  - way2: 4 to 100, 94.5 on average (the 4 is prompt 142). 1 prompt got all 100.
  - mixed: 93 to 100, 97.7 on average. 9 prompts got all 100.

## The 3 GPT models together

| Model | ok | empty | refusals | thinking (average) | cost | minutes |
|---|---|---|---|---|---|---|
| GPT-6 Luna | 299 | 1 | 32 | 3,972 | $0.78 | 158 |
| GPT-6.2 Sol | 300 | 0 | 0 | 818 | $6.73 | 118 |
| GPT-6.3 Astra | 300 | 0 | 0 | 92 | $18.41 | 153 |

- Total cost of all runs: $30.54 of the $50 limit.
- 0 API errors and 0 cut-offs in all 3 GPT runs.
- Ceiling risk: Astra averages 99.7 on way1 (79 of 100 prompts perfect), so way1 is nearly too easy for it. Way2 still separates the models.
- To decide: keep the prompts and explain Luna's 32 refusals in the report, or change the wording of `first_word` and `end_phrase` (all models would run again).
