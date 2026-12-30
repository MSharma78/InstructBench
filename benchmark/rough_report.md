# Rough report: T23 full run

My notes after each model finishes its 300 prompts. These notes are rough, and the real report comes in T29.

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
  - These answers will score low in T25 because the marks are missing, not because of the token limit.
  - To do: count missing P marks for all models in T24 or T26.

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
