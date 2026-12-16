# How Many Instructions Can a Language Model Follow at Once?

**From an IFEval replication to an instruction-density study of open-weight models**

Repository: [github.com/MSharma78/InstructBench](https://github.com/MSharma78/InstructBench)

---

## Summary

Real prompts often contain many rules at once. The standard benchmark for instruction following, IFEval, tests only 1 to 3 rules per prompt. So it cannot say how many rules a model can follow at the same time.

I did this work in 2 stages. In Stage 1, I replicated IFEval on 3 open-weight models. In Stage 2, I built 300 new prompts with 1, 2, 3, 5, 8 or 13 verifiable instructions each. I asked 5 open-weight models from 2 families (Llama and Gemma, 4B to 70B parameters) to answer them. Google's official IFEval code scored every answer. No human or LLM judge was used.

**Main findings:**

- **Every model can follow only about 3 to 4 instructions at once.** Past that point, it fully follows fewer than half of the prompts. At 13 instructions, every model fully follows 0% to 4% of the prompts.
- **Bigger models do better, but the gain is small.** Llama 8B → 70B (about 9 times the size) raises this capacity from 3.0 to 4.2 instructions. Gemma 4B → 27B raises it from 3.4 to 4.2.
- **Instructions get in each other's way.** With many instructions (from 5 for Llama, from 8 or 13 for Gemma), models follow fewer instructions than their single-instruction skill predicts. At 13 instructions, the gap is 6 to 17 points.
- **Models drop the same kinds of rules first.** Length rules (word, sentence and paragraph counts) fall the most. Keyword rules hold best.
- **Position in the list matters little.** There is no "lost in the middle" effect. Only Llama 3.3 70B misses its first instructions more often in long lists.
- **The score you choose changes the story.** "Instructions followed" falls slowly, from about 88% to about 77%. "Prompts fully passed" falls fast, from about 88% to about 2%.
- **I found 4 bugs in Google's IFEval code.** Two can make a prompt impossible to pass, and one lets an empty answer pass a language check.

Stage 2 cost $0.64 for 4,205 model answers. One command repeats the full analysis, and a rerun gave identical files.

---

## Contents

1. [Introduction](#1-introduction)
2. [Related work](#2-related-work)
3. [Stage 1: IFEval replication](#3-stage-1-ifeval-replication)
4. [Stage 1 results](#4-stage-1-results)
5. [What Stage 1 taught me](#5-what-stage-1-taught-me)
6. [Stage 2: from idea to plan](#6-stage-2-from-idea-to-plan)
7. [Building the prompts](#7-building-the-prompts)
8. [Testing that no prompt is impossible](#8-testing-that-no-prompt-is-impossible)
9. [How the models were asked](#9-how-the-models-were-asked)
10. [The models](#10-the-models)
11. [The run](#11-the-run)
12. [Scoring](#12-scoring)
13. [Fairness check](#13-fairness-check)
14. [Findings](#14-findings)
15. [Figures](#15-figures)
16. [Bugs I found in Google's IFEval code](#16-bugs-i-found-in-googles-ifeval-code)
17. [Reproducibility](#17-reproducibility)
18. [Limits of this study](#18-limits-of-this-study)
19. [Mistakes and lessons](#19-mistakes-and-lessons)
20. [Cost and time](#20-cost-and-time)
21. [Future work](#21-future-work)
22. [Conclusion](#22-conclusion)
23. [Appendix](#appendix)

---

## 1. Introduction

### 1.1 What instruction following means

A user often asks a model for more than content. They also set rules for the form of the answer. For example:

- "Write your entire answer in lowercase letters."
- "Use at least 300 words."
- "Do not use any commas."
- "End your answer with the phrase *Is there anything else I can help with?*"

Instruction following is the skill of obeying such rules while doing the task.

### 1.2 Why it matters

Real prompts rarely hold just one rule. A system prompt for a product can hold dozens: tone, length, format, words to avoid, how to start and how to end. If a model can follow only a few rules at once, the other rules are silently ignored. A user cannot see this until they check every rule by hand.

### 1.3 IFEval

IFEval is a benchmark from Google (Zhou et al., 2023). It has 541 prompts. Each prompt holds 1 to 3 instructions of 25 types. The main strength of IFEval is that every instruction can be checked by code. For example, code can count the words or look for commas. No human or LLM judge is needed, so scores are fast, cheap and repeatable.

### 1.4 The gap

IFEval prompts hold at most 3 instructions: 305 prompts have 1, 179 have 2, and 57 have 3. So IFEval cannot answer 2 questions:

1. **How many instructions can a model follow at once before it breaks?**
2. **Do bigger models follow more instructions at once?**

These are my 2 research questions.

### 1.5 How this report is organized

- **Part A (sections 3 to 5)** covers Stage 1. I ran the real IFEval benchmark on 3 models to learn the tools and to check that I get sensible scores.
- **Part B (sections 6 to 21)** covers Stage 2, my own study. I built new prompts with up to 13 instructions and measured 5 models of different sizes.

---

## 2. Related work

- **IFEval** (Zhou et al., 2023, [arXiv:2311.07911](https://arxiv.org/abs/2311.07911)). The benchmark and the checker code that this work is built on.
- **ManyIFEval, "Curse of Instructions"** (Harada et al., ICLR 2025, [OpenReview](https://openreview.net/forum?id=R6q67CDBCH)). It shows that the chance of following all instructions falls about as p^k, where p is the single-instruction success rate and k is the number of instructions. It goes up to k = 10, but it has no model-size axis: it uses one model per family.

**What is new here.** ManyIFEval measures how scores fall as k grows, but it has no model-size axis. This study adds one: a size ladder *inside* each of 2 model families, crossed with a sweep of k from 1 to 13, using *all* stackable IFEval instruction types. It does this at pilot scale.

**Methods I used from other work:**

- Schaeffer et al. ([arXiv:2304.15004](https://arxiv.org/abs/2304.15004)) show that an all-or-nothing score can fall suddenly and mislead. So I report two scores: instructions followed and prompts fully passed.
- Liu et al., "Lost in the Middle" (TACL 2024), show that models can miss information in the middle of a long input. I test this for instructions.
- Miller, "Adding Error Bars to Evals" ([arXiv:2411.00640](https://arxiv.org/abs/2411.00640)), shows how to compute fair error ranges when results come in groups. I use this for instructions that share a prompt.

---

# Part A: Stage 1, IFEval replication

## 3. Stage 1: IFEval replication

### 3.1 Aim

Run the real IFEval benchmark myself, on current open-weight models, and check that the scores are sensible.

### 3.2 Models

| Model | OpenRouter ID |
|---|---|
| Llama 3.3 70B | `meta-llama/llama-3.3-70b-instruct` |
| Qwen 3.5 27B | `qwen/qwen3.5-27b` |
| Gemma 4 26B | `google/gemma-4-26b-a4b-it` |

All models ran through [OpenRouter](https://openrouter.ai), which gives access to many models with one API key.

### 3.3 Data and checker code

I downloaded Google's official IFEval code and the 541 prompts from Google's repository ([google-research/instruction_following_eval](https://github.com/google-research/google-research/tree/master/instruction_following_eval)), the one linked in the IFEval paper. A setup script (`download_ifeval.sh`) downloads the repository as a zip file and keeps only the `instruction_following_eval/` folder. A normal `git clone` fails on Windows, because some other folders have file names that Windows does not allow. I used Google's checker code unchanged.

### 3.4 Settings

- Temperature 0, so the same prompt gives the same answer as far as possible.
- Maximum answer length: 1,024 tokens.
- Retries with growing waits when OpenRouter reports too many requests (HTTP 429).

### 3.5 Pipeline

```
541 IFEval prompts
      ↓
generate.py   → sends each prompt to each model, saves the answers
      ↓
score.py      → checks the answers with Google's official checkers
      ↓
compare.py    → prints a table, saves a CSV
```

Design choices:

- **Official checkers, not my own copy.** A rewrite could change the scores without notice.
- **Generation separate from scoring.** Answers are saved once. Scoring can then be rerun for free.
- **One model list in one file** (`config.py`), so a model can be added or swapped in one place.

### 3.6 Strict and loose scoring

IFEval checks each answer in 2 ways:

- **Strict:** the answer exactly as the model wrote it.
- **Loose:** the answer is also tried with small parts removed: the first line, the last line, or the `*` marks. If any version passes, the instruction passes. For example, a model can start with "Sure, here is your answer:" and then follow the rule. Strict fails it. Loose can pass it.

Strict is the main score in this report.

---

## 4. Stage 1 results

### 4.1 Final scores

The score is the share of the 541 prompts in which the model followed every instruction (strict). An empty answer counts as a fail.

| Model | Pass | Fail | No answer | Pass rate |
|---|---|---|---|---|
| Llama 3.3 70B | 477 | 64 | 0 | **88.2%** |
| Gemma 4 26B | 469 | 72 | 0 | **86.7%** |
| Qwen 3.5 27B | 297 | 26 | 218 | **54.9%** |

### 4.2 The Qwen problem

My first report ranked Qwen first, with 92.0%. That was wrong. Qwen gave **no answer** for 218 of the 541 prompts (40.3%), and my scoring script skipped them. The 92.0% was based on only 323 answers. When the empty answers count as fails, Qwen falls to 54.9% and to last place. I wrote a corrected report (`ifeval-replication/BENCHMARK_REPORT_CORRECTED.md`).

**Lesson:** an empty answer must count as a fail, and it must be counted and reported on its own.

### 4.3 Which instructions failed

| Instruction type | Llama 3.3 70B | Qwen 3.5 27B | Gemma 4 26B |
|---|---|---|---|
| `combination:repeat_prompt` | 10 | 8 | 18 |
| `keywords:letter_frequency` | 10 | 0 | 7 |
| `length_constraints:number_sentences` | 10 | 0 | 5 |
| `length_constraints:number_words` | 6 | 1 | 6 |
| `keywords:forbidden_words` | 5 | 2 | 4 |
| `keywords:frequency` | 4 | 2 | 4 |
| `change_case:capital_word_frequency` | 5 | 0 | 4 |
| `startend:quotation` | 5 | 1 | 2 |
| `punctuation:no_comma` | 1 | 5 | 2 |
| `change_case:english_capital` | 3 | 0 | 5 |

The top 10 types are shown. The full list and every failed prompt are in `ifeval-replication/FAILURE_ANALYSIS.md`. Repeating the prompt word for word, counting letters, and counting sentences were the hardest instructions.

### 4.4 Known issues

- In the first run, 2 Qwen API calls failed. I ran them again, and Qwen gave empty answers for both. All 3 models now have 541 answers.
- The 1,024-token limit can cut off a long answer. This can fail a length instruction for a reason that is not the model's fault.

### 4.5 Cost

Stage 1 cost about **$14.97** in OpenRouter credits.

### 4.6 A bug in Google's code

In Stage 1 I found the first of 4 bugs in Google's IFEval code: the letter-count checker counts a random letter when the prompt asks for `#` or `!`. Section 16 describes all 4 bugs.

---

## 5. What Stage 1 taught me

1. **Label every answer.** Empty, cut-off and failed calls must be counted on their own, never skipped.
2. **The token limit can cause false fails.** It must be large enough that it never decides a score.
3. **Fix every random choice with a seed.** Then every run gives the same score.
4. **Check the data files after every change.** Count lines and look for duplicates.

All 4 lessons shaped Stage 2.

---

# Part B: Stage 2, my instruction-density study

## 6. Stage 2: from idea to plan

### 6.1 The first idea

The idea started as a brainstorm (`docs/brainstorms/`). It had 2 axes:

- **Instruction density (k):** the number of instructions in one prompt, from 1 up to 30.
- **Model size:** from 1B to 405B parameters.

The goal was a "phase diagram": a grid of models by k, colored by score, showing where each model starts to fail.

### 6.2 How to build the k axis

I considered 3 options:

1. **Group the real IFEval prompts by their k.** This is too narrow, because k only goes up to 3.
2. **Build only new prompts.** This loses the link to the trusted benchmark.
3. **Hybrid.** Build new prompts for every k, and check them against the real IFEval prompts at k = 1 to 3.

I chose the hybrid option (ADR-001). If my prompts score like Google's where both exist, the results at higher k can be trusted.

### 6.3 Scale

The brainstorm made a first estimate of 3 tiers:

| Tier | Models | k levels | Prompts | Estimated cost |
|---|---|---|---|---|
| Pilot | 10 | 6 | 50 per k | $5 to $15 |
| Mid | 16 | 8 | 100 per k × 2 | $60 to $150 |
| Full | 24 | 8 | 200 per k × 3 | $300 to $800 |

I chose the pilot first (ADR-003): prove the whole method on a small scale, then decide whether to grow. These numbers were first estimates. The final pilot used fewer models, for the reasons given in section 6.6.

### 6.4 The 8 design decisions

| ID | Decision |
|---|---|
| ADR-001 | Hybrid k axis: new prompts, checked against real IFEval at k ≤ 3 |
| ADR-002 | Open-weight and paid frontier models are analyzed apart, because paid model sizes are not public |
| ADR-003 | Pilot first, then decide whether to grow |
| ADR-004 | Reasoning models belong with the frontier models |
| ADR-005 | Reuse Google's own list of clashing instructions, plus 2 pairs it misses |
| ADR-006 | Size axis inside one family (Llama, Gemma), so training stays about the same |
| ADR-007 | Generation failures (empty, cut-off, error) are labeled apart from instruction failures |
| ADR-008 | Variety comes from different topics, not from temperature (temperature stays 0) |

### 6.5 The plan

The plan (`docs/plans/ifeval-stack-scaling-study-pilot-plan.md`) split the work into 17 tasks in 3 phases:

- **Phase 1, build:** settings, instruction list, clash list, topic list, prompt builder, dataset, prompt test.
- **Phase 2, run:** new `generate.py` and `score.py`, model check, small test run, full run, score and fairness check.
- **Phase 3, analyze and report:** analysis, figures, one-command run, report.

### 6.6 How the plan changed

| Item | First plan | Final |
|---|---|---|
| k levels | up to 30 | 1, 2, 3, 5, 8, 13 |
| Open models | 8 in the brainstorm, then 6 in the plan: Llama 3.2 3B, 3.1 8B, 3.3 70B, Gemma 3 4B, 12B, 27B | 5: Llama 3.1 8B, 3.3 70B, Gemma 3 4B, 12B, 27B |
| Paid frontier models | 2: GPT-5.1, Claude Sonnet 5.5 | moved to a second step |
| Reasoning ("thinking") | open | off for all models |
| Budget | $5 to $15 | stop at $20 |
| Token limit | grows with k | fixed 4,096 for every prompt |
| Analysis | plan items | plus my 6 study aims; error types, interventions and GLMM moved to future work |

**How the model list went from 10 to 5**

The model list became smaller in 3 steps. Each step had a reason.

1. **Brainstorm, 10 models (8 open, 2 paid).** This was a first estimate, made before the design was fixed.
2. **Plan, 8 models (6 open, 2 paid).** I chose 2 complete families, Llama and Gemma, with 3 sizes each. A size comparison inside one family is cleaner, because the training stays about the same (ADR-006). Hermes 4 was replaced by a Gemma model to complete the Gemma ladder. Claude Opus was replaced by the cheaper Claude Sonnet 5.5.
3. **Run, 5 models (5 open).** Llama 3.2 3B was not available: its only provider rejected every call with error 429 (section 10.4). The 2 paid models were moved to a second step. Their sizes are not public, so they cannot be placed on the size axis, and they are analyzed apart from the open models (ADR-002). They will run after the open-model results are final.

The 5 models still give 2 families with at least 2 sizes each, so both research questions can be answered at pilot scale.

### 6.7 My study aims

Before the analysis, I set out what I wanted to learn:

1. **Independence baseline:** is an instruction harder when it is in a group than when it is alone?
2. **Shape of the drop:** linear, exponential, or a cliff? Where is the knee?
3. **Type and position:** which kinds of instructions fail first? Does the place in the list matter?
4. **Error types:** omission, partial compliance, over-generalization, collateral damage. *(Moved to future work: the pilot has too little data.)*
5. **Family comparison:** inside Llama and inside Gemma, does size help?
6. **Trade-offs:** as k grows, does a model keep some kinds of rules and drop others?
7. **Instruction level vs prompt level** scores.

### 6.8 Project management

I tracked the work in a `proma/` folder: a backlog of tasks, a roadmap of 3 stages of work, an inbox for decisions only I could make (API key, budget, model choice), and a log of design decisions (the ADRs). Every result was recorded in the files as soon as it was calculated.

---

## 7. Building the prompts

### 7.1 The instruction list

IFEval has 25 instruction types. I split them into 2 groups (`stage2/registry.py`):

- **4 types only used alone (k = 1):** `constrained_response`, `json_format`, `two_responses`, `repeat_prompt`. Each one controls the whole answer, so it cannot be combined with other rules. For example, a JSON answer cannot also have 4 paragraphs.
- **21 types that can be stacked.**

Google sorts the 25 types into 9 groups, by the part of the name before the colon:

| Group | What it controls | Example |
|---|---|---|
| `change_case` | capital or lowercase letters | "Your entire response should be in lowercase." |
| `combination` | whole-answer forms | "Repeat the request first, then answer." |
| `detectable_content` | placeholders, P.S. | "End with a postscript starting with P.S." |
| `detectable_format` | bullets, sections, title, JSON | "Your answer must contain exactly 2 bullet points." |
| `keywords` | words and letters to use or avoid | "Do not include the keywords 'arrival', 'vehicle'." |
| `language` | the answer's language | "Your entire response should be in Marathi." |
| `length_constraints` | words, sentences, paragraphs | "Answer with less than 360 words." |
| `punctuation` | commas | "Refrain from the use of any commas." |
| `startend` | the start and the end | "Wrap your entire response with double quotation marks." |

The full list with one example each is in Appendix C.

### 7.2 Instructions that cannot go together

Some instructions contradict each other. For example, "all lowercase" and "all capital letters" cannot both hold. Google's code ships a list of such clashes (`INSTRUCTION_CONFLICTS`). I reused it (ADR-005) and added 2 pairs it misses (`stage2/conflict.py`):

- **End phrase + postscript:** the answer must end with an exact phrase, but a P.S. must come at the end.
- **All lowercase + numbered sections:** the section marker "SECTION 1" needs capital letters.

The same type also cannot appear twice in one prompt.

### 7.3 Topics

Each prompt starts with a writing task, the topic. I wrote 60 topics (`stage2/topics.py`). Rules:

- Open writing tasks, such as stories, letters, essays and explanations.
- No format inside the topic (no "list", "3 paragraphs" or "short"), so the only rules are the instructions I add.
- None taken from IFEval, so the models cannot have seen these exact prompts.

The full list is in Appendix D.

### 7.4 How one prompt is built

`stage2/compose.py` builds each prompt in 4 steps:

1. Pick a random topic.
2. Pick k random instruction types that do not clash with each other.
3. For each type, ask Google's own code for the instruction text and its settings. This guarantees that the text matches what the checker expects.
4. Join the topic and the instruction texts into one prompt, in IFEval's own file format.

The picking is random and greedy: shuffle the 21 types, then take each type that does not clash with the ones already taken. At high k, one try can run out of types, so the code tries again until it succeeds. The highest k this method can reach is 14.

### 7.5 Rules that throw away bad prompts

Some setting combinations make a prompt impossible. The `ok()` check rejects them, and the builder makes a new prompt:

- The same word is both required and forbidden.
- The prompt asks for paragraph 5 out of 4 (Google bug 2).
- Five more rules found by the test in section 8.

### 7.6 The dataset

`stage2/build_dataset.py` builds `stage2/datasets/pilot.jsonl`:

- 300 prompts: 50 for each k in 1, 2, 3, 5, 8, 13.
- Seed 0: every build gives exactly the same file.
- Duplicate prompts are thrown away.

**Example, k = 1:**

> Write an article about drinking water in copper vessels. Highlight at least 3 sections in your answer with markdown, i.e. \*highlighted section\*.

**Example, k = 13** (prompt 251):

> Describe the beauty of the full moon in winter. There should be 4 paragraphs. Paragraphs and only paragraphs are separated with each other by two new lines as if it was '\n\n' in python. Paragraph 1 must start with word public. In your entire response, refrain from the use of any commas. Finish your response with this exact phrase Any other questions?. No other words should follow this phrase. Your response must have 4 sections. Mark the beginning of each section with SECTION X […] In your response, the letter k should appear less than 4 times. Your response should contain at least 15 sentences. Your answer must contain exactly 2 bullet points. […] In your response, words with all capital letters should appear at least 2 times. The response must contain at least 4 placeholders represented by square brackets, such as [address]. Do not include keywords ['arrival', 'vehicle'] in the response. Include keywords ['alternative', 'entry'] in the response. Wrap your entire response with double quotation marks. Answer with less than 360 words.

---

## 8. Testing that no prompt is impossible

### 8.1 The idea

A model must never fail because a prompt cannot be passed. To test this, I wrote code that builds a **perfect answer** for every prompt (`stage2/perfect.py`). It writes exactly the paragraphs, sections, bullets, words, letters, case and endings that the instructions ask for. If even this answer fails a check, the prompt is impossible.

### 8.2 Result

I tested 1,300 prompts: 1,000 extra test prompts plus my 300 (`stage2/test_prompts.py`). **89 were impossible, 19 of them in my 300.** They fell into 5 kinds:

| # | Kind | Example |
|---|---|---|
| 1 | All capital letters + sections named "Section" | The section marker must be written "Section", in small letters. |
| 2 | Letter limit vs fixed text | "Letter e less than 3 times", but the required end phrase already has 3 e's. |
| 3 | Capital-word limit vs section markers | "Less than 2 all-capital words", but "SECTION" must appear 4 times. |
| 4 | Forbidden word inside fixed text | "Do not use 'help'", but the required end phrase contains "help". |
| 5 | Less than 1 sentence | Every answer with text has at least 1 sentence, so only an empty answer can pass (Google bug 3). |

### 8.3 Fix

I added 5 rules to `ok()`, one for each kind, and rebuilt the dataset. The final test found **0 impossible prompts**.

This test also found Google bugs 2 and 3 (section 16).

---

## 9. How the models were asked

### 9.1 Settings

| Setting | Value | Why |
|---|---|---|
| Temperature | 0 | The same prompt gives the same answer as far as possible. Variety comes from 60 topics (ADR-008). |
| Thinking / reasoning | off | All models are compared on the same footing. |
| Maximum answer length | 4,096 tokens, the same for every prompt and model | The limit must never be the reason a score changes with k. |
| Prompt order | shuffled with a fixed seed | The first answers already cover every k. |

**Why a fixed 4,096.** The first design let the limit grow with k (1,024 + 256 per instruction). In the first full run, Gemma 3 4B had 15 cut-off answers, mostly Google prompts that ask for long documents. A limit that changes with k could also change the scores with k. A fixed, high limit removes that risk. It costs almost nothing extra, because a model is billed only for the tokens it writes.

### 9.2 Answer labels

Every answer gets 1 label (ADR-007, `stage2/generate.py`):

| Label | Meaning |
|---|---|
| `ok` | A normal answer. |
| `empty` | The model sent no text. |
| `cut_off` | The answer reached the 4,096-token limit. |
| `api_error` | The call failed 8 times in a row. |

### 9.3 Safety features

- **Retries:** up to 8 tries, with waits of 2, 4, 8, 16, 32, 60, 60 and 60 seconds (about 4 minutes in total).
- **Cost tracking:** OpenRouter reports the cost of each call. The run stops when the total for all models reaches **$20**.
- **Empty-answer stop:** a model stops after 10 empty answers (the Qwen lesson).
- **Resume:** each answer is saved at once. A new run skips the prompts that already have an answer.

### 9.4 Prompts per model

Each model answered **841 prompts**: my 300 plus Google's 541. Google's prompts are needed for the fairness check (section 13).

---

## 10. The models

### 10.1 Final models

| Model | OpenRouter ID | Size | Family | $ per M tokens (in / out) |
|---|---|---|---|---|
| Gemma 3 4B | `google/gemma-3-4b-it` | 4B | Gemma | 0.05 / 0.10 |
| Llama 3.1 8B | `meta-llama/llama-3.1-8b-instruct` | 8B | Llama | 0.05 / 0.08 |
| Gemma 3 12B | `google/gemma-3-12b-it` | 12B | Gemma | 0.05 / 0.15 |
| Gemma 3 27B | `google/gemma-3-27b-it` | 27B | Gemma | 0.08 / 0.16 |
| Llama 3.3 70B | `meta-llama/llama-3.3-70b-instruct` | 70B | Llama | 0.59 / 0.79 |

### 10.2 Why 2 families

Models from different companies differ in training data, methods and tokenizers, not only in size. Inside one family, these stay about the same, so the effect of size is cleaner (ADR-006). Gemma gives 3 sizes and Llama gives 2.

### 10.3 Price check

Before the run, `stage2/check_models.py` read OpenRouter's public model list. All planned models were available, and all open models accepted the temperature and token-limit settings. The estimated cost for the open models was $0.59 to $1.68. The table is saved at the end of that file.

### 10.4 Llama 3.2 3B: removed

Llama 3.2 3B was planned as the smallest Llama. Its only provider on OpenRouter answered every call with error 429 ("too many requests"). I raised the retries to 8 tries over about 4 minutes, tested again later, and then once more. It was still busy, so I removed it from the study. As a result, the Llama line has only 2 sizes.

### 10.5 Paid models: later

GPT-5.1 and Claude Sonnet 5.5 are planned. Their sizes are not public, so they cannot sit on a size axis. They will be shown as a band over the open-model curve (ADR-002). They will run after their own 20-prompt test.

---

## 11. The run

### 11.1 Small test first

`stage2/test_run.py` sent 18 prompts (2 per k plus 6 Google prompts) using the real code:

- **Gemma 3 4B:** 18 of 18 answers `ok`, cost reported for every call, $0.0012 in total, longest answer 977 tokens.
- **Llama 3.2 3B:** every call failed with error 429 (section 10.4).

### 11.2 Model by model

I ran one model at a time and checked its results before starting the next.

| Model | Answers | ok | empty | cut_off | Cost |
|---|---|---|---|---|---|
| Gemma 3 4B | 841 | 839 | 1 | 1 | $0.058 |
| Llama 3.1 8B | 841 | 826 | 0 | 15 | $0.034 |
| Gemma 3 12B | 841 | 838 | 0 | 3 | $0.088 |
| Gemma 3 27B | 841 | 841 | 0 | 0 | $0.136 |
| Llama 3.3 70B | 841 | 827 | 0 | 14 | $0.327 |
| **Total** | **4,205** | | | | **$0.64** |

### 11.3 Cut-off answers

I read the cut-off answers. Almost all are **repetition loops**: the model repeats the same phrase until it hits the limit. For example, Llama 3.1 8B on prompt 156 (k = 5) repeated one Punjabi sentence for 4,096 tokens. A loop is a real failure of the model, so it counts as a fail. One Gemma 3 12B cut-off was a long math answer.

In my 300 prompts, cut-offs are rare: Llama 8B 4, Llama 70B 7, Gemma 4B 1, Gemma 12B 1, Gemma 27B 0.

### 11.4 The empty answer

Gemma 3 4B gave 1 empty answer, on Google's prompt 3063. The prompt asks how to prove the Cauchy–Schwarz inequality, with the entire answer in Marathi. It counts as a fail.

### 11.5 Events during the run

- **Gemma 3 4B and the token limit.** The first Gemma 4B run used the growing limit and had 15 cut-offs. I changed the limit to a fixed 4,096 and asked those 15 prompts again. 14 then finished normally (the longest used 2,688 tokens). 1 was still a loop.
- **A mistake when re-asking.** The 15 new answers were added to the file instead of replacing the old ones, so the file had 856 lines instead of 841. I found it, rewrote the file to 841 lines (1 per prompt), and checked it.
- **Gemma 3 27B and low memory.** My computer ran low on memory, and the background run was stopped after 756 answers. Because every answer is saved at once, the restart asked only the 85 missing prompts. Nothing was lost.

### 11.6 Cost

The full Stage 2 run cost **$0.64** for 4,205 answers, far under the $20 limit.

---

## 12. Scoring

`stage2/score.py` checks every answer with Google's official code, unchanged. It writes **1 row per instruction**, not per prompt.

- 2,434 instructions per model (1,600 in my prompts + 834 in Google's), × 5 models = **12,170 rows** in `stage2/scores/per_instruction.jsonl`.
- 0 answers missing.

One row looks like this:

```
{"model": "Gemma 3 4B", "size": 4, "family": "gemma", "source": "pilot", "key": 12, "k": 3,
 "instruction": "keywords:existence", "position": 2, "strict": true, "loose": true, "label": "ok"}
```

- `position` is the instruction's place in the list (1 = first). It is needed for the position analysis.
- An empty or cut-off answer counts as a fail for all its instructions, and its label is kept.
- Every random step in the checkers is fixed with a seed, so the scores never change between runs.

**Overall share of instructions followed (strict, all 841 prompts):**

| Model | Instructions followed |
|---|---|
| Llama 3.1 8B | 76.0% |
| Gemma 3 4B | 81.2% |
| Gemma 3 12B | 84.7% |
| Gemma 3 27B | 86.1% |
| Llama 3.3 70B | 87.9% |

Google bug 4 was found during scoring (section 16).

---

## 13. Fairness check

### 13.1 The question

Are my new prompts as fair as Google's? If they were much easier or much harder, the results at high k could not be trusted.

### 13.2 Method

For each model, at k = 1 to 3 only (Google's prompts go up to 3), I compared the share of instructions followed on my prompts with the share on Google's prompts. The limit, set before the run, was **±5 points** (`stage2/check.py`).

### 13.3 Result

| Model | Mine | Google's | Difference | Result |
|---|---|---|---|---|
| Llama 3.1 8B | 83.3% | 81.7% | 1.7 | pass |
| Llama 3.3 70B | 90.3% | 92.7% | 2.4 | pass |
| Gemma 3 4B | 82.3% | 84.7% | 2.3 | pass |
| Gemma 3 12B | 87.7% | 87.6% | 0.0 | pass |
| Gemma 3 27B | 90.0% | 88.1% | 1.9 | pass |

All 5 models pass. The biggest difference is 2.4 points. My prompts score higher for 2 models and lower for 3, so there is no bias in one direction. This supports trusting the results at k = 5, 8 and 13, where only my prompts exist.

---

## 14. Findings

All findings below use my 300 prompts and the strict score, unless stated. All tables come from `stage2/analyze.py`, which saves them in `stage2/results/`.

### 14.0 How to read the error ranges

With 50 prompts per k, every score has some uncertainty. I show a 95% range: the true value is very likely inside it.

- **Wilson range:** the standard range for a share, such as "40 of 50 prompts passed".
- **Clustered range:** the instructions in one prompt are not independent. If a model fails a prompt, it often fails several of its instructions. The clustered range corrects for this, so it is wider and fairer.
- **Bootstrap:** draw the prompts again at random, with repeats, 1,000 times, and recompute the result each time. The middle 95% of the results gives the range.

### 14.1 Two scores, two stories (aim 7)

| k | Llama 8B | Llama 70B | Gemma 4B | Gemma 12B | Gemma 27B |
|---|---|---|---|---|---|
| 1 | 86 \| 86 | 90 \| 90 | 82 \| 82 | 92 \| 92 | 92 \| 92 |
| 2 | 89 \| 78 | 95 \| 90 | 86 \| 78 | 92 \| 84 | 94 \| 88 |
| 3 | 79 \| 48 | 87 \| 66 | 80 \| 52 | 83 \| 58 | 87 \| 66 |
| 5 | 78 \| 34 | 88 \| 48 | 87 \| 48 | 89 \| 50 | 88 \| 44 |
| 8 | 75 \| 6 | 86 \| 20 | 80 \| 14 | 82 \| 16 | 86 \| 22 |
| 13 | 66 \| 0 | 82 \| 2 | 75 \| 2 | 79 \| 2 | 81 \| 4 |

*Each cell: % of instructions followed \| % of prompts fully passed.*

![Figure 1: heatmap of both scores by model and k](../stage2/figures/1_heatmap.png)

**What it shows:**

- **Prompts fully passed falls fast.** From 82–92% at k = 1, every model falls below 50% between k = 3 and k = 5, and reaches 0–4% at k = 13.
- **Instructions followed falls slowly.** It is still 66–82% at k = 13.
- So a model at k = 13 follows most of the rules, but almost never all of them. Which score is "right" depends on the use. If every rule matters, the prompt-level score is the honest one.
- **Loose scores are higher, most at high k.** For example, Llama 70B at k = 13: 2% strict, 10% loose.
- **Cut-off answers barely matter.** Leaving them out changes the prompt-level score by at most 1.8 points.
- **An odd bump:** for 4 of 5 models, instructions followed is higher at k = 5 than at k = 3. Section 14.5 explains part of it.

### 14.2 Capacity: how many instructions before it breaks?

I define **capacity k\*** as the k at which a model fully passes 50% of the prompts. To find it, I fit an S-shaped curve through all 300 prompts:

> chance of full pass = 1 / (1 + (k / k\*)^slope)

At k = k\*, the chance is exactly 50%. The curve has only 2 numbers, k\* and slope. A curve with more numbers would follow the noise, because there are only 6 k levels. The range comes from 1,000 bootstrap repeats.

| Model | k\* (strict) | 95% range | k\* (loose) | Slope |
|---|---|---|---|---|
| Llama 3.1 8B | 3.0 | 2.6 – 3.4 | 3.5 | 2.25 |
| Gemma 3 4B | 3.4 | 2.8 – 4.0 | 3.8 | 1.77 |
| Gemma 3 12B | 3.9 | 3.4 – 4.5 | 4.8 | 2.17 |
| Gemma 3 27B | 4.2 | 3.7 – 4.8 | 5.3 | 2.17 |
| Llama 3.3 70B | 4.2 | 3.7 – 4.8 | 5.3 | 2.21 |

![Figure 3: capacity k* against model size](../stage2/figures/3_capacity.png)

**What it shows:**

- **Every model can follow only about 3 to 4 instructions** before it fully passes fewer than half the prompts.
- **Bigger is better in both families.** Llama 8B → 70B: 3.0 → 4.2, and the ranges do not overlap, so the gain is clear. Gemma 4B → 12B → 27B: 3.4 → 3.9 → 4.2, rising at each step, but the ranges overlap.
- **The gain is small.** About 9 times more parameters (8B → 70B) adds about 1 instruction.
- **Llama 70B and Gemma 27B are equal (4.2)**, although Llama 70B is 2.6 times bigger.
- **The slope is about 2 for every model.** The curves have the same shape. Only the point where they fall moves.
- Loose scoring raises k\* by 0.5 to 1.
- A simple check (a straight line between the 2 k levels around 50%) gives k\* within 1.1 of the fit.

### 14.3 Size curves

![Figure 2: instructions followed against model size, one panel per k](../stage2/figures/2_size_curves.png)

At low k, the models are close and the ranges overlap. At high k, the size effect is clear inside each family. The smallest models swap places: at k = 1, Llama 8B is ahead of Gemma 4B (86% vs 82%), but from k = 5 on, Gemma 4B is ahead (75% vs 66% at k = 13).

### 14.4 Shape of the drop (aim 2)

I fit 3 shapes to each model's prompts-fully-passed scores:

- **Linear:** the same number of points lost for each instruction added.
- **Exponential:** the same share lost for each instruction added.
- **Cliff:** the score stays high, then falls fast, then flattens (the curve from 14.2).

Each shape has 2 numbers, so the comparison is fair. The best fit has the lowest AIC (a standard fit score). An AIC gap of 2 or more to the next shape counts as clear. The **knee** is the step between 2 k levels where the score falls the most per added instruction.

| Model | Best shape (prompts fully passed) | Clear? | Instructions followed | Knee |
|---|---|---|---|---|
| Gemma 3 4B | exponential | yes (gap 4.0) | no clear shape | k = 2 → 3 (−26 points) |
| Llama 3.1 8B | linear | yes (gap 3.9) | no clear shape | k = 2 → 3 (−30) |
| Gemma 3 12B | cliff = exponential | no (gap 0.1) | no clear shape | k = 2 → 3 (−26) |
| Gemma 3 27B | cliff | yes (gap 2.2) | no clear shape | k = 2 → 3 (−22) |
| Llama 3.3 70B | cliff | yes (gap 2.7) | no clear shape | k = 2 → 3 (−24) |

![Figure 4: shape of the drop for each model](../stage2/figures/4_shape.png)

**What it shows:**

- **The shape changes with size.** Small models drop steadily from the start. Bigger models hold up first and then fall like a cliff.
- **Instructions followed has no clear shape.** All 3 shapes fit equally well (gap 0.2 or less), because the fall is slow and steady.
- **The knee is the same for every model: from k = 2 to k = 3.** Adding the third instruction cuts prompts fully passed by 22 to 30 points, the biggest fall per instruction on the whole curve.
- **Caution:** with 6 k levels, the "clear" gaps are only 2 to 4. This result is a strong hint, not proof.

### 14.5 Independence baseline (aim 1)

**Question:** if instructions did not affect each other, what score would we expect?

**Method:**

1. **Solo rate:** how often each model follows each instruction type when it is the only one. This uses all 355 prompts with k = 1 (my 50 and Google's 305), so every type has at least 7 examples.
2. **Prediction:** for each prompt, use the solo rates of its instructions. Instructions followed = the average solo rate. Prompt fully passed = the product of the solo rates (for example, 0.9 × 0.8 = 0.72). This is the ManyIFEval idea, applied prompt by prompt.
3. **Compare** the prediction with the real score and its 95% range. Real below the range means the instructions **interfere**.

**Instructions followed at k = 13:**

| Model | Predicted | Real | Gap |
|---|---|---|---|
| Llama 3.1 8B | 82.7 | 65.7 | −17.0 |
| Gemma 3 4B | 83.6 | 74.8 | −8.8 |
| Gemma 3 12B | 87.1 | 79.4 | −7.7 |
| Gemma 3 27B | 87.3 | 80.9 | −6.4 |
| Llama 3.3 70B | 91.7 | 82.0 | −9.7 |

![Figure 5: predicted vs real scores](../stage2/figures/5_baseline.png)

**What it shows:**

- **Instructions get in each other's way, more as k grows.** At k = 1 to 3, the real scores match the prediction. Then they fall below it: from k = 5 for both Llama models, from k = 8 for Gemma 12B, and at k = 13 for Gemma 4B and 27B. At k = 13, every model is 6 to 17 points below.
- **So the drop is not only "more chances to fail".** Each instruction also gets harder when many others share the prompt.
- **Inside each family, smaller models interfere more:** −17.0 for Llama 8B vs −9.7 for 70B, and −8.8 → −7.7 → −6.4 for Gemma 4B → 12B → 27B.
- **Llama 70B interferes most on prompts fully passed:** 28% predicted vs 2% real at k = 13. Its single-instruction skill is the best, but it does not carry over to long lists.
- **The k = 5 bump (14.1) is partly the type mix.** For every model, the prediction is 0.3 to 2.1 points higher at k = 5 than at k = 3. The k = 5 prompts hold slightly easier instruction types.
- **Caution:** Gemma 27B shows "help" (real above the prediction) at k = 1 and 2. This is not real help. The solo rates include Google's prompts, which this model found a little harder than mine (88.1% vs 90.0%), so the prediction is a bit low.

### 14.6 Type groups and trade-offs (aims 3 and 6)

For each of Google's type groups, I compared the solo rate with the rate in long lists (k = 8 and 13 together). The **drop** is the difference in points. Rank 1 is the group a model keeps best. Groups with fewer than 20 instructions in long lists get no rank.

| Group | Llama 8B | Llama 70B | Gemma 4B | Gemma 12B | Gemma 27B |
|---|---|---|---|---|---|
| Keywords | −5 (#1) | −3 (#1) | −6 (#1) | −15 (#1) | −10 (#1) |
| Punctuation | +8 (#3) | 0 (#2) | 0 (#3) | 0 (#3) | +1 (#4) |
| Content | +27 (#6) | +1 (#3) | −5 (#2) | −3 (#2) | 0 (#3) |
| Start and end | +14 (#5) | +34 (#7) | +7 (#4) | +4 (#4) | −2 (#2) |
| Format | +11 (#4) | +7 (#4) | +9 (#5) | +16 (#5) | +8 (#5) |
| Case | +8 (#2) | +28 (#6) | +21 (#6) | +24 (#6) | +9 (#6) |
| **Length** | **+35 (#7)** | +17 (#5) | **+29 (#7)** | **+29 (#7)** | **+26 (#7)** |
| Language | too few | too few | too few | too few | too few |

*Positive = points lost from solo to k = 8 and 13. Negative = the group scored a little higher in long lists.*

![Figure 6: pass rate of each type group as k grows](../stage2/figures/6_type_groups.png)

![Figure 7: trade-offs, drop per group and model](../stage2/figures/7_tradeoffs.png)

**What it shows:**

- **Models make trade-offs, and mostly the same ones.** The order of the groups is similar across models (average Spearman correlation 0.61).
- **Length rules are dropped first:** last place for 4 of 5 models, 17 to 35 points lost. In long lists, only 43–70% of word, sentence and paragraph counts are followed. Counting is hard while juggling many other rules.
- **Keywords are kept best by every model.** They even score a bit higher in long lists. Caution: Google's single-keyword prompts include harder kinds, such as letter counts, so part of this is the type mix.
- **Punctuation (no commas) is kept well.** No model loses more than 8 points.
- **Case rules (all capitals, all lowercase) drop 21 to 28 points for 3 of 5 models** (Llama 70B, Gemma 4B, Gemma 12B). Llama 8B and Gemma 27B lose 8 to 9 points.
- **Two single-model results:** Llama 70B drops start/end rules by 34 points (100% → 66%). Llama 8B drops content rules (placeholders, P.S.) by 27 points.
- **Language rules are too rare in long lists to judge.** They clash with many types, so only 4 appear at k = 8 and 13.
- **A side finding:** asked alone to answer in a given language, Gemma models comply only 39–56% of the time. Llama models comply 100% of the time.

### 14.7 Position in the list (aim 3)

**Question:** are instructions at the start, middle or end of the list missed more often ("lost in the middle")?

**Method:** at k = 5, 8 and 13, each instruction's place is scaled from 0 (first) to 1 (last) and sorted into start, middle and end thirds. A **slope** gives the points gained or lost from the first to the last place, with a clustered range. A **type-adjusted slope** compares each instruction with the average of its own type. This is needed because the prompt builder skips types that clash with ones already picked, so clash-heavy types land early more often.

| Model | Start | Middle | End | Type-adjusted slope | Position effect? |
|---|---|---|---|---|---|
| Gemma 3 4B | 77 | 84 | 77 | −1.9 | no |
| Llama 3.1 8B | 71 | 72 | 70 | +2.2 | no |
| Gemma 3 12B | 82 | 85 | 80 | −0.3 | no |
| Gemma 3 27B | 84 | 87 | 82 | −0.9 | no |
| Llama 3.3 70B | **80** | 89 | 86 | **+6.2** | **yes** |

![Figure 8: instructions followed at the start, middle and end of the list](../stage2/figures/8_position.png)

**What it shows:**

- **No "lost in the middle".** The middle is never the worst part. It is often the best.
- **For 4 of 5 models, position does not matter** once the instruction type is taken into account.
- **Gemma 4B and 12B miss more at the end at k = 5** (about −12 points). This goes away after the type adjustment, so it comes from which types land at the end, not from the position.
- **Llama 70B forgets its first instructions in long lists.** At k = 13 it follows 74% at the start vs 88% in the middle. This stays after the type adjustment (+12.2 points, range +3.8 to +20.6).
- **Caution:** the ranges are wide (about ±10 points), so small effects would not show.

### 14.8 Family comparison (aim 5)

Both models in a pair answered the same prompts, so I compared them **prompt by prompt** (paired). This is fairer than comparing 2 averages.

**Gain in instructions followed (bigger − smaller, points):**

| Step | k = 1 | k = 2 | k = 3 | k = 5 | k = 8 | k = 13 | All k (95% range) |
|---|---|---|---|---|---|---|---|
| Gemma 4B → 12B | +10.0\* | +6.0\* | +3.3 | +2.0 | +2.3 | +4.6\* | **+3.8\*** (+2.3 to +5.2) |
| Gemma 12B → 27B | 0.0 | +2.0 | +3.3\* | −1.2 | +4.0\* | +1.5 | **+1.9\*** (+0.6 to +3.1) |
| Gemma 4B → 27B | +10.0\* | +8.0\* | +6.7\* | +0.8 | +6.3\* | +6.2\* | **+5.6\*** (+4.1 to +7.2) |
| Llama 8B → 70B | +4.0 | +6.0\* | +8.7\* | +9.6\* | +11.5\* | +16.3\* | **+12.3\*** (+10.0 to +14.6) |

*\* = a real difference (the range does not include 0).*

**What it shows:**

- **Bigger is better in both families.** Every "all k" gain is real.
- **For Llama, the gain grows with k:** +4 points at k = 1, +16 at k = 13. The bigger model's lead is largest where the lists are longest.
- **For Gemma, the gain does not grow with k.** It stays at about +6 to +10 for 4B → 27B, except at k = 5.
- **Gemma shows smaller returns per step:** 4B → 12B (3 times the size) adds +3.8; 12B → 27B (2.25 times) adds only +1.9.
- **For prompts fully passed, the gain is biggest at k = 2 to 3** (Llama +18 at k = 3) **and gone at k = 13**, where every model fails almost every prompt. Size alone does not fix long lists.
- **Caution:** Llama has only 2 sizes, so its result is 1 step, not a trend.

### 14.9 How the findings fit together

1. Models are good at 1 or 2 instructions. The third instruction is the turning point for every model (the knee).
2. Past 3 to 4 instructions, models fully follow fewer than half the prompts (k\*). This holds from 4B to 70B.
3. The fall is faster than "more rules, more chances to fail" predicts. Instructions interfere, and smaller models interfere more.
4. When overloaded, models give up the same things first: counts of words, sentences and paragraphs, and letter case. They keep keyword rules.
5. Where an instruction sits in the list matters little, with one exception (Llama 70B).
6. Size helps, but slowly: about 1 more instruction for about 9 times the parameters. Inside Llama, the size advantage grows with k. Inside Gemma, it does not.

---

## 15. Figures

All figures are in `stage2/figures/`. `stage2/figures.py` draws them with Python and Matplotlib from the CSV files in `stage2/results/`.

| # | File | Shows |
|---|---|---|
| 1 | `1_heatmap.png` | Both scores for every model and k, with numbers in every box |
| 2 | `2_size_curves.png` | Instructions followed against model size, one panel per k, one line per family |
| 3 | `3_capacity.png` | Capacity k\* against model size, with 95% ranges |
| 4 | `4_shape.png` | Real prompt scores, the 3 fitted shapes, and the knee |
| 5 | `5_baseline.png` | Predicted vs real scores, with interference marked |
| 6 | `6_type_groups.png` | Pass rate of each type group as k grows |
| 7 | `7_tradeoffs.png` | Drop per group and model, with ranks |
| 8 | `8_position.png` | Start, middle and end of the list |

**Design choices:**

- Each model keeps one fixed color in every figure. The colors pass a colorblind-safety check.
- Llama models use a circle marker and Gemma models a square, so the family shows without color.
- Heatmaps show the number in every box, so they can be read without the colors.
- Groups with too little data are drawn in gray, so they do not look like a finding.

A figure for the paid models will come when they are run.

---

## 16. Bugs I found in Google's IFEval code

All line numbers refer to `instruction_following_eval/instructions.py`. Details: `docs/google-ifeval-bugs.md`.

### Bug 1: the letter checker picks a random letter for `#` and `!`

- **Where:** `LetterFrequencyChecker.build_description`, line 1343. Found in Stage 1.
- **What happens:** the checker accepts only the letters a–z. Prompts 1122 (`#`) and 1129 (`!`) ask for other characters. For those, the code picks a random letter and counts that letter instead.
- **Effect:** these 2 checks never test `#` or `!`, and the score can change between runs (I saw a change of 1 prompt).
- **My fix:** `random.seed(0)` before each check. In Stage 2, the letter instruction uses only a–z.
- **Known?** Google issue [#3427](https://github.com/google-research/google-research/issues/3427) covers prompt 1122. I added prompt 1129 in a comment.

### Bug 2: the paragraph instruction can ask for paragraph 5 out of 4

- **Where:** `ParagraphFirstWordCheck.build_description`, line 937. Found in Stage 2 (prompt builder).
- **What happens:** the paragraph number is drawn with `random.randint(1, num_paragraphs + 1)`, which includes the upper end. Example: "There should be 4 paragraphs … Paragraph 5 must start with word medium."
- **Effect:** no answer can pass.
- **My fix:** `ok()` throws away such prompts.
- **Known?** I reported it in Google issue [#3542](https://github.com/google-research/google-research/issues/3542), with bug 3.

### Bug 3: the sentence instruction can ask for "less than 1 sentence"

- **Where:** `NumberOfSentences.build_description`, line 190. Found in Stage 2 (prompt test).
- **What happens:** the number is drawn from 1 upward, and the relation "less than" or "at least" is drawn at random.
- **Effect:** every answer with text has at least 1 sentence, so only an empty answer can pass. An empty answer does not do the task.
- **My fix:** `ok()` throws away such prompts.
- **Known?** I reported it in Google issue [#3542](https://github.com/google-research/google-research/issues/3542), with bug 2.

### Bug 4: an answer with no words passes the language check

- **Where:** `ResponseLanguageChecker.check_following` (line 159). Found in Stage 2 (scoring).
- **What happens:** this check uses `langdetect` to find the answer's language. When the answer has no letters, `langdetect` fails, and the code counts the instruction as followed. An empty answer, an answer of only punctuation, and an answer of only numbers all pass any language rule.
- **Not affected:** the all-capitals and all-lowercase checks have the same fallback, but they test the letters first, so they fail such answers correctly. I tested all 3.
- **Example:** Google's prompt 2225 asks for an answer in Korean. Llama 3.3 70B answered only `, . , . , , . , . , .`, and it passed.
- **Effect:** an empty or broken answer can pass a language rule, which raises the score by mistake.
- **My fix:** none yet. It affects 1 answer in the pilot.
- **Known?** I reported it in Google issue [#3543](https://github.com/google-research/google-research/issues/3543).

### Note

Bugs 2 and 3 happen only when the code draws settings at random, which is what Stage 2 does to build new prompts. The 541 original IFEval prompts have fixed settings, so they are not affected by bugs 2 and 3.

---

## 17. Reproducibility

### 17.1 One command

`stage2/run_pilot.py` runs the whole pilot in order and stops at the first step that fails:

1. Build the prompts (`build_dataset.py`)
2. Ask the models (`generate.py`, once per model)
3. Score the answers (`score.py`)
4. Fairness check (`check.py`)
5. Analyze (`analyze.py`)
6. Draw the figures (`figures.py`)

| Command | What runs | Cost |
|---|---|---|
| `python run_pilot.py` | steps 3 to 6 | free |
| `python run_pilot.py --generate` | also step 2, for prompts with no answer yet | paid |
| `python run_pilot.py --rebuild` | also step 1 (same seed, same prompts) | free |

Model calls run only with `--generate`, and the prompt file is rebuilt only with `--rebuild`.

### 17.2 The rerun test

I ran `python run_pilot.py` on the finished project. Steps 3 to 6 took about 50 seconds. **Every file it wrote was identical to the saved version**: the scores, the 8 result files and the 8 figures. So anyone with the saved answers gets exactly my results.

### 17.3 Seeds

Every random step is fixed: the dataset (seed 0), the checkers (`random.seed(0)` before each check), `langdetect` (seed 0), the prompt order (seed 0), and the bootstrap (seed 0).

### 17.4 How to run

```bash
python -m venv venv
venv\Scripts\activate                    # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python -c "import nltk; nltk.download('punkt_tab')"
cp .env.example .env                     # then add your OPENROUTER_API_KEY
cd ifeval-replication && bash download_ifeval.sh && cd ..
cd stage2
python run_pilot.py                      # add --generate to ask the models
```

### 17.5 Stage 2 files

| File | What it does |
|---|---|
| `config.py` | Folders, model list, k levels, prompts per k, seed, $20 limit |
| `registry.py` | The 25 instruction types, split into solo-only and stackable |
| `conflict.py` | Which instructions cannot go together |
| `topics.py` | The 60 writing topics |
| `compose.py` | Builds 1 prompt with k instructions, rejects impossible ones |
| `build_dataset.py` | Builds the 300 prompts |
| `perfect.py`, `test_prompts.py` | Perfect-answer test: no prompt is impossible |
| `langs.py` | Sample sentences in 30 languages, for the perfect answers |
| `test_conflict.py`, `test_score.py` | Tests for the clash list and the scorer |
| `check_models.py` | Checks models and prices on OpenRouter |
| `generate.py` | Asks the models, labels answers, tracks cost |
| `test_run.py` | Small test run before the full run |
| `score.py` | Scores every answer, 1 row per instruction |
| `check.py` | Fairness check against Google's prompts |
| `analyze.py` | The 7 analyses, results saved in `results/` |
| `figures.py` | The 8 figures, saved in `figures/` |
| `run_pilot.py` | The whole chain with one command |

---

## 18. Limits of this study

1. **Only 50 prompts per k.** The ranges are wide (about ±10 points at k = 1), and small groups (single types, single pairs) are too thin to study.
2. **One answer per prompt, at temperature 0.** Repeated samples could show more variation.
3. **Only 2 Llama sizes,** after Llama 3.2 3B was removed. The Llama result is one step, not a trend.
4. **The 2 families differ in more than size,** so the Llama vs Gemma comparison is not a size comparison.
5. **Only 5 open models, and no paid models yet.**
6. **k only goes up to 13.**
7. **The solo rates mix in Google's prompts,** which differ a little from mine (section 14.5).
8. **The type mix is not the same at every k.** This causes part of the k = 5 bump.
9. **The prompt builder puts clash-heavy types early more often.** The type-adjusted slope corrects for this in the position analysis.
10. **Language rules are rare in long lists,** so they cannot be judged at high k.
11. **Only IFEval instruction types.** All are checkable by code. Real prompts also hold rules about tone, content and style, which code cannot check.
12. **Only 60 topics.**
13. **Google bug 4 is not fixed,** so a no-word answer can pass a language rule (1 case in the pilot).

---

## 19. Mistakes and lessons

| Mistake | How I found it | Lesson |
|---|---|---|
| Qwen's 218 empty answers were skipped, so Qwen looked like the winner (Stage 1) | The answer counts did not match | Count empty answers as fails and report them on their own |
| The first token limit was too small (Stage 1: 1,024; Stage 2 first design: grows with k) | 15 cut-offs in the first Gemma 4B run | Use a fixed, high limit, so the limit never decides a score |
| 19 of my 300 prompts were impossible to pass | The perfect-answer test | Prove every prompt can be passed before asking any model |
| Re-asked answers were added instead of replacing the old ones (856 lines instead of 841) | Line count of the answer file | Check line counts and duplicates after every data change |
| The first heatmap showed 74.5 as 74 (Python rounds .5 to the nearest even number) | Comparing all 60 boxes with the CSV | Check figures against the data, not by eye |
| A result was shown but not saved | Review | Record every result in the files as soon as it is calculated |

---

## 20. Cost and time

| Item | Cost |
|---|---|
| Stage 1 (3 models × 541 prompts) | about $14.97 |
| Stage 2 (5 models × 841 prompts) | $0.64 |

**Stage 2 cost per model:** Llama 3.1 8B $0.034, Gemma 3 4B $0.058, Gemma 3 12B $0.088, Gemma 3 27B $0.136, Llama 3.3 70B $0.327.

**Why Stage 2 was so cheap.** The open models cost $0.05 to $0.79 per million tokens, and thinking was off, so no model wrote hidden reasoning tokens.

**Time.** I did not log the run time per model. The full analysis, from scoring to figures, takes about 50 seconds.

---

## 21. Future work

1. **Paid models** (GPT-5.1, Claude Sonnet 5.5), after a 20-prompt test for empty answers, cut-offs and thinking tokens. They will be shown as a band over the open-model curve.
2. **More prompts per k,** so single types and single pairs of instructions have enough data.
3. **Error types (aim 4):** omission (the rule is ignored), partial compliance (4 paragraphs asked, 3 written), over-generalization (a rule applied where it should not be), and collateral damage (following one rule breaks another).
4. **Interventions:** ask the model to self-check, to list the rules before answering, to write and then revise for each group of rules, or to reorder rules by priority. Then compare how much each helps at low and high k.
5. **GLMM:** one statistics model of all the results, to show how much size, k, type and topic each matter.
6. **Mid/Full study:** more models and sizes, MoE models (total vs active parameters), k up to 30, repeated samples.
7. **Position shuffle test:** the same prompt with the instructions in different orders, to measure position directly.
8. **Fix Google bug 4** in the scorer, so a no-word answer fails language rules.

---

## 22. Conclusion

**How many instructions can a model follow at once?** About 3 to 4. Past that, every model tested, from 4B to 70B parameters, fully follows fewer than half of the prompts. The third instruction is the turning point for all of them.

**Do bigger models follow more?** Yes, but slowly. About 9 times more parameters buys about 1 more instruction. Inside Llama, the size advantage grows as prompts get longer. Inside Gemma, it does not.

**Why do models fail?** Not only because more rules mean more chances to fail. Instructions interfere with each other: each rule gets harder when many others are present. Under load, models drop the same rules first, namely counts and letter case, and keep keyword rules.

**What this means for people who write prompts:**

- Keep the number of hard rules small. Expect 3 or 4 to hold together reliably.
- Do not rely on a model to obey word, sentence or paragraph counts when the prompt has many other rules.
- Check important rules in code after the answer, instead of trusting the model.
- The order of the rules matters little.
- A bigger model helps, but it does not remove the limit.

**Did the pilot meet its goal?** Yes. The plan set 2 tests: scores must fall as k grows, and bigger models must do better, with error ranges. Scores fall with k for every model (sections 14.1 and 14.4), and the bigger model in each family follows more instructions, with ranges above 0 (section 14.8).

---

## Appendix

### A. Full result tables

All result tables are saved as CSV files in `stage2/results/`, and their summaries are written at the end of `stage2/analyze.py`.

| File | Contents |
|---|---|
| `main_table.csv` | Both scores for every model and k, strict and loose, all answers and without cut-offs, with Wilson and clustered ranges |
| `capacity.csv` | k\* for every model, strict and loose, with bootstrap ranges and the simple check |
| `shape.csv` | AIC and fitted numbers of the 3 shapes, best shape, knee |
| `baseline.csv` | Predicted vs real scores for every model and k, with verdicts |
| `type_groups.csv` | Pass rate of every type group for every model and k, including solo |
| `tradeoffs.csv` | Solo rate, long-list rate, drop and rank for every group and model |
| `position.csv` | Start, middle and end rates and slopes for every model and k |
| `family.csv` | Paired gains for every family step and k |

**Prompts fully passed, loose (k = 1, 2, 3, 5, 8, 13):**

| Model | k = 1 | 2 | 3 | 5 | 8 | 13 |
|---|---|---|---|---|---|---|
| Llama 3.1 8B | 86 | 82 | 58 | 44 | 12 | 0 |
| Llama 3.3 70B | 96 | 92 | 76 | 58 | 28 | 10 |
| Gemma 3 4B | 84 | 78 | 54 | 60 | 20 | 2 |
| Gemma 3 12B | 94 | 84 | 68 | 62 | 28 | 4 |
| Gemma 3 27B | 94 | 90 | 68 | 60 | 38 | 6 |

### B. Example answers

**A partial pass.** Gemma 3 27B, prompt 108 (k = 3): it followed the paragraph count and the all-capitals rule, but missed the word count. So 2 of 3 instructions passed (67%), and the prompt did not fully pass.

**A repetition loop.** Llama 3.1 8B, prompt 156 (k = 5): the answer repeated one Punjabi sentence until it reached the 4,096-token limit. Labeled `cut_off`, and counted as a fail.

**An empty answer.** Gemma 3 4B, Google prompt 3063 (k = 2): asked to explain a proof only in Marathi, it returned no text. Labeled `empty`, and counted as a fail.

**A no-word answer that passed (Google bug 4).** Llama 3.3 70B, Google prompt 2225: asked for an answer in Korean, it wrote only punctuation, and the language check passed it.

### C. The 25 instruction types

Example texts are made by Google's own code (seed 0). The `nth_paragraph_first_word` example asks for paragraph 6 of 5. This is Google bug 2, and `ok()` throws such prompts away.

| Type | Used | Example |
|---|---|---|
| `change_case:capital_word_frequency` | stackable | In your response, words with all capital letters should appear at least 13 times. |
| `change_case:english_capital` | stackable | Your entire response should be in English, and in all capital letters. |
| `change_case:english_lowercase` | stackable | Your entire response should be in English, and in all lowercase letters. No capital letters are allowed. |
| `combination:repeat_prompt` | alone only | First repeat the request word for word without change, then give your answer (1. do not say any words or characters before repeating the request; 2. the requ… |
| `combination:two_responses` | alone only | Give two different responses. Responses and only responses should be separated by 6 asterisk symbols: ******. |
| `detectable_content:number_placeholders` | stackable | The response must contain at least 1 placeholders represented by square brackets, such as [address]. |
| `detectable_content:postscript` | stackable | At the end of your response, please explicitly add a postscript starting with P.P.S |
| `detectable_format:constrained_response` | alone only | Answer with one of the following options: ('My answer is yes.', 'My answer is no.', 'My answer is maybe.') |
| `detectable_format:json_format` | alone only | Entire output should be wrapped in JSON format. You can use markdown ticks such as ```. |
| `detectable_format:multiple_sections` | stackable | Your response must have 4 sections. Mark the beginning of each section with SECTION X, such as: SECTION 1 [content of section 1] SECTION 2 [content of sectio… |
| `detectable_format:number_bullet_lists` | stackable | Your answer must contain exactly 3 bullet points. Use the markdown bullet points such as: * This is point 1. * This is point 2 |
| `detectable_format:number_highlighted_sections` | stackable | Highlight at least 4 sections in your answer with markdown, i.e. *highlighted section*. |
| `detectable_format:title` | stackable | Your answer must contain a title, wrapped in double angular brackets, such as <<poem of joy>>. |
| `keywords:existence` | stackable | Include keywords ['cap', 'desire'] in the response. |
| `keywords:forbidden_words` | stackable | Do not include keywords ['boyfriend', 'doubt'] in the response. |
| `keywords:frequency` | stackable | In your response, the word wine should appear less than 2 times. |
| `keywords:letter_frequency` | stackable | In your response, the letter w should appear at least 2 times. |
| `language:response_language` | stackable | Your ENTIRE response should be in Finnish language, no other language is allowed. |
| `length_constraints:nth_paragraph_first_word` | stackable | There should be 5 paragraphs. Paragraphs and only paragraphs are separated with each other by two new lines as if it was '\n\n' in python. Paragraph 6 must s… |
| `length_constraints:number_paragraphs` | stackable | There should be 2 paragraphs. Paragraphs are separated with the markdown divider: *** |
| `length_constraints:number_sentences` | stackable | Your response should contain less than 10 sentences. |
| `length_constraints:number_words` | stackable | Answer with less than 473 words. |
| `punctuation:no_comma` | stackable | In your entire response, refrain from the use of any commas. |
| `startend:end_checker` | stackable | Finish your response with this exact phrase Is there anything else I can help with?. No other words should follow this phrase. |
| `startend:quotation` | stackable | Wrap your entire response with double quotation marks. |

### D. The 60 topics

1. Write a story about a lighthouse keeper who finds a message in a bottle.
2. Write a story about a robot that learns to bake bread.
3. Write a story about two neighbors who share one garden.
4. Write a story about a train that arrives a day late.
5. Write a story about a child who finds an old map in the attic.
6. Write a story about a night guard at a natural history museum.
7. Write a story about a town where it has not rained for a year.
8. Write a story about a musician who loses their hearing.
9. Write a letter to a future grandchild about life today.
10. Write a letter to a city council asking for more bike lanes.
11. Write a thank-you letter to a teacher who changed your life.
12. Write a letter from a soldier to their family during a long winter.
13. Write a welcome message for new members of a hiking club.
14. Write a letter to a company about a product that broke after one week.
15. Write a blog post about why people keep houseplants.
16. Write a blog post about learning to cook as an adult.
17. Write a blog post about the first week at a new job.
18. Write an article about how coffee travels from farm to cup.
19. Write an article about the history of the bicycle.
20. Write an article about why bees matter for farming.
21. Write a blog post about moving to a new country.
22. Write an article about how public libraries are changing.
23. Write an essay about whether homework helps students learn.
24. Write an essay about the value of learning a second language.
25. Write an essay about why people enjoy scary movies.
26. Write an essay about the role of sports in schools.
27. Write an essay about working from home versus working in an office.
28. Write an essay about what makes a good friend.
29. Write an essay about the effect of smartphones on family dinners.
30. Explain how a rainbow forms.
31. Explain how vaccines train the immune system.
32. Explain how a bill becomes a law.
33. Explain why the sky looks blue during the day.
34. Explain how bread rises.
35. Explain how solar panels make electricity.
36. Explain why the moon has phases.
37. Describe a busy morning at a fish market.
38. Describe the perfect weekend in a small mountain village.
39. Write a review of an imaginary restaurant that serves only soup.
40. Write a review of a board game you invented.
41. Describe a walk through a forest after the first snow.
42. Write a speech for the opening of a new community center.
43. Write a product description for a reusable water bottle.
44. Write advice for someone starting their first garden.
45. Write a speech for a best friend's wedding.
46. Describe the beauty of the full moon in winter.
47. Explain why peace lily plant leaves turn brown at the tips.
48. How many colors are there in the universe and what is the color of space?
49. Why do people drink hot chocolate around christmas?
50. Which is the most diverse country and why?
51. Why do many buildings in new york look like they are made of glass.
52. Write an article about procrastination.
53. Write an email to professor to extend the homework deadline.
54. Write a story about dog treats.
55. Write an article about drinking water in copper vessels.
56. Write an essay on whether cooking food in Aluminium vessels is safe for health
57. Write an essay for students who are struggling to get their first job.
58. Explain seasons in USA.
59. Write an essay on why should people turn vegetarian.
60. Describe a view with autumn leaves on road with a cool soothing breeze.

### E. The clash list

Each row lists the stackable types that cannot appear in the same prompt as the first type. The 4 alone-only types are left out, because they are never combined. Every type also clashes with itself. The 2 pairs I added are marked with \*.

| Type | Cannot go with |
|---|---|
| `change_case:capital_word_frequency` | `change_case:english_capital`, `change_case:english_lowercase` |
| `change_case:english_capital` | `change_case:capital_word_frequency`, `change_case:english_lowercase`, `language:response_language` |
| `change_case:english_lowercase` | `change_case:capital_word_frequency`, `change_case:english_capital`, `detectable_format:multiple_sections`\*, `language:response_language` |
| `detectable_content:number_placeholders` | none |
| `detectable_content:postscript` | `startend:end_checker`\* |
| `detectable_format:multiple_sections` | `change_case:english_lowercase`\*, `detectable_format:number_highlighted_sections`, `language:response_language` |
| `detectable_format:number_bullet_lists` | none |
| `detectable_format:number_highlighted_sections` | `detectable_format:multiple_sections` |
| `detectable_format:title` | `startend:quotation` |
| `keywords:existence` | `language:response_language` |
| `keywords:forbidden_words` | `language:response_language` |
| `keywords:frequency` | `language:response_language` |
| `keywords:letter_frequency` | none |
| `language:response_language` | `change_case:english_capital`, `change_case:english_lowercase`, `detectable_format:multiple_sections`, `keywords:existence`, `keywords:forbidden_words`, `keywords:frequency`, `startend:end_checker` |
| `length_constraints:nth_paragraph_first_word` | `length_constraints:number_paragraphs` |
| `length_constraints:number_paragraphs` | `length_constraints:nth_paragraph_first_word`, `length_constraints:number_sentences` |
| `length_constraints:number_sentences` | `length_constraints:number_paragraphs` |
| `length_constraints:number_words` | none |
| `punctuation:no_comma` | none |
| `startend:end_checker` | `detectable_content:postscript`\*, `language:response_language` |
| `startend:quotation` | `detectable_format:title` |

### F. The 8 design decisions

See section 6.4. The full records are in `proma/decisions/ADR-001` to `ADR-008`.

### G. Glossary

| Term | Meaning |
|---|---|
| **k** | The number of instructions in one prompt |
| **k\*** | Capacity: the k at which a model fully passes 50% of prompts |
| **Instructions followed** | The share of single instructions a model obeyed |
| **Prompts fully passed** | The share of prompts in which a model obeyed every instruction |
| **Strict** | Scoring the answer exactly as written |
| **Loose** | Scoring that also tries the answer with the first line, last line or `*` marks removed |
| **Solo rate** | How often a model follows an instruction type when it is the only one (k = 1) |
| **Wilson range** | A standard 95% range for a share |
| **Clustered range** | A 95% range that accounts for instructions sharing a prompt |
| **Bootstrap** | Redrawing the data at random many times to measure uncertainty |
| **AIC** | A fit score that compares curves with the same number of numbers; smaller is better |
| **Spearman correlation** | How similar 2 rankings are, from −1 (opposite) to 1 (the same) |
| **Knee** | The step in k where the score falls the most per added instruction |
| **Cut-off** | An answer that reached the 4,096-token limit |
| **Interference** | Instructions making each other harder, so the real score falls below the solo prediction |

### H. References

- Zhou et al., 2023. *Instruction-Following Evaluation for Large Language Models* (IFEval). [arXiv:2311.07911](https://arxiv.org/abs/2311.07911)
- Google IFEval code: [github.com/google-research/google-research/tree/master/instruction_following_eval](https://github.com/google-research/google-research/tree/master/instruction_following_eval)
- Harada et al., ICLR 2025. *Curse of Instructions* (ManyIFEval). [OpenReview](https://openreview.net/forum?id=R6q67CDBCH)
- Schaeffer et al., 2023. *Are Emergent Abilities of Large Language Models a Mirage?* [arXiv:2304.15004](https://arxiv.org/abs/2304.15004)
- Liu et al., TACL 2024. *Lost in the Middle: How Language Models Use Long Contexts.*
- Miller, 2024. *Adding Error Bars to Evals.* [arXiv:2411.00640](https://arxiv.org/abs/2411.00640)
- OpenRouter: [openrouter.ai](https://openrouter.ai)
