# Brainstorm: Instruction Following Benchmark

Benchmark of 300 prompts with 100 instructions each.

## 1. Design

- Define what one "instruction" is in this benchmark.
- Choose the instruction categories, for example format, length, words, structure, content, order and style.
- Write many instruction types, because 100 instructions need variety. Plan for 100+ types, with settings that change each time.
- Make each type checkable by code. Avoid rules that need a human or an LLM judge.
- Choose the writing task: one task type for all prompts, or many topics.

## 2. Clashes and fairness

- List the pairs of types that clash, for example "under 200 words" and "10 paragraphs of 50 words".
- Write a settings check, like `ok()`, for clashes that depend on numbers.
- Write a perfect-answer builder that proves every prompt can be passed. This is the most important test at 100 instructions.

## 3. Checkers

- Write one checker for each instruction type.
- Write unit tests for each checker: one pass case and one fail case.
- Test edge cases: empty answer, cut-off answer, and markdown.

## 4. Build the dataset

- Write the prompt builder with a fixed seed, so a rerun gives the same 300 prompts.
- Mix the order of the instructions, so position can be studied.
- Save the dataset as one JSONL file.

## 5. Pilot run

- Run a small test first, for example 10 prompts on 2 models.
- Check the answer length.
- Check the cost before the full run.

## 6. Full run

- Choose the open models: sizes and families.
- Run 300 prompts on each model with fixed settings (temperature, thinking and token limit).

## 7. Scoring and analysis

- Score each instruction, then each prompt.
- Main numbers: the share of instructions followed, and which types fail most.
- Study position: do models drop instructions at the start, middle or end?
- Compare model sizes.

## 8. Write-up

- Write the report and the README.
- Release the dataset, checkers and results.

## Decisions

- For every prompt, k = 100
- The main score is the share of instructions followed. "100% followed" is not the pass score.
- I reach 100 instructions in 2 ways, and I use both:
  - **Way 1: repeat with new words.** Types like "use the word X" repeat, and X changes each time.
  - **Way 2: apply a type to one part.** The answer has a fixed structure, for example 10 numbered paragraphs. Then a type applies to one paragraph, for example "Paragraph 3 is in all lowercase".
- The 300 prompts are in 3 groups of 100:
  - Prompts 1 to 100 use only Way 1.
  - Prompts 101 to 200 use only Way 2.
  - Prompts 201 to 300 mix Way 1 and Way 2. Each single prompt has both kinds of instruction, in mixed order. The split is 50 Way 1 and 50 Way 2. The 50 Way 2 rules go 5 to each paragraph.
- One instruction is one rule that code can check as pass or fail.
- Every answer is in English.
- Every prompt asks for an expository essay, for example "Write an essay that explains how bees make honey."
- I use 100 topics. Each topic appears once in each group (Way 1, Way 2, mixed). So a difference between the groups does not come from the topic.
- Way 1 words come from a fixed list of 800 common English nouns, with no double-letter words.
- The mix of the Way 1 types:
  - Way 1 only (prompts 1 to 100): 60 "use the word", 20 "use the word at least n times", 16 "do not use the word" and 4 "letter fewer than n times".
  - Mixed (prompts 201 to 300): 30, 10, 8 and 2 of the same types, so 50 in total.
- In Way 2, each paragraph gets exactly 10 rules (10 × 10 = 100).
- Way 1 rules check the whole answer, including any text before P1 or after P10.
- Word checks ignore upper and lower case. "RIVER" counts for "Use the word *river*".
- The 100 rules in a prompt are shuffled and numbered 1 to 100, so I can study position.
- I write my own checkers. I do not adapt Google's IFEval checkers.
- If a paragraph is missing or badly marked, its Way 2 rules count as failed. I also report how often the structure breaks.
- I use the strict score only.
- For rules with a number (for example "P7 has fewer than X words"), Claude proposes a range for each type and I approve it.
- I test open models only, through OpenRouter, like in the pilot.
- I test 7 models from 2 families:
  - Qwen 3.5: `qwen/qwen3.5-9b`, `qwen/qwen3.5-27b`, `qwen/qwen3.5-122b-a10b`, `qwen/qwen3.5-397b-a17b`
  - Nemotron 3: `nvidia/nemotron-3-nano-30b-a3b`, `nvidia/nemotron-3-super-120b-a12b`, `nvidia/nemotron-3-ultra-550b-a55b`
- Settings: temperature 0, thinking off, 1 answer for each prompt. The token limit starts at 8,192. If any answer is cut off, I raise the limit and ask again. No cut-off answers stay in the final data, except loops: an answer that repeats the same words until the limit is a real failure, and I keep it as it is.
- If a model cannot turn thinking off, I keep it with thinking on. The report marks it, because thinking can raise its score apart from its size.
- I do not fix an OpenRouter provider. OpenRouter chooses it, and I save the provider name with each answer.
- The cost limit is $20. The run stops if it reaches this limit. The estimate is about $8.
- Every result has a 95% confidence interval, so I can tell a real difference from luck.
- All code for this benchmark is in `benchmark/`. Working code from `bench/` can be reused.
- Tasks live only in `benchmark/plan.md`, as a checklist. 
- Output: a report and a README. The dataset is released on GitHub.
- Every essay has 10 paragraphs. The model marks them P1, P2, ... P10.

## Instruction Types

**Keywords**

- `keywords:existence`: Include keywords ['access', 'chest'] in the response.
- `keywords:frequency`: The word brick should appear at least 1 times.
- `keywords:forbidden_words`: Do not include keywords ['rice', 'tower'].
- `keywords:letter_frequency`: The letter n should appear less than 3 times.

**Length**

- `length_constraints:number_sentences`: Less than 16 sentences.
- `length_constraints:number_words`: Answer with less than 350 words.
- `length_constraints:nth_paragraph_first_word`: 2 paragraphs, and paragraph n starts with a given word.

**Content**

- `detectable_content:number_placeholders`: At least 2 placeholders in square brackets, such as [address].

**Format**

- `detectable_format:number_bullet_lists`: Exactly 4 markdown bullet points.
- `detectable_format:number_highlighted_sections`: Highlight at least 4 sections, such as \*highlighted section\*.

**Start and end**

- `startend:end_checker`: End with "Is there anything else I can help with?"
- `startend:quotation`: Wrap the whole response in double quotation marks.

**Case**

- `change_case:capital_word_frequency`: At least 13 words in ALL CAPITALS.
- `change_case:english_capital`: The whole response is in English, in capital letters.
- `change_case:english_lowercase`: The whole response is in English, in lowercase letters.

**Punctuation**

- `punctuation:no_comma`: Do not use any commas.

**More Instructions**

- Do not use words that contain double letters.
- Person: write strictly in the first person, or in the second person.
- Number format: spell out numbers below 10, and use numerals for 10 and above.

## Type grouping (draft)

**Way 1: repeats with a new word or letter each time. The rule applies to the whole essay.**

- `keywords:existence`: "Use the word *river*."
- `keywords:frequency`: "Use the word *garden* at least 3 times."
- `keywords:forbidden_words`: "Do not use the word *sweet*."
- `keywords:letter_frequency`: "Use the letter z fewer than 4 times."

**Way 2: applies to one paragraph (P1 to P10).**

- `length_constraints:number_sentences`: "P5 has fewer than 4 sentences."
- `length_constraints:number_words`: "P7 has fewer than 40 words."
- `length_constraints:nth_paragraph_first_word`: "P2 starts with the word *however*."
- `detectable_content:number_placeholders`: "P6 has at least 2 placeholders, such as [name]."
- `detectable_format:number_bullet_lists`: "P9 has exactly 3 bullet points."
- `detectable_format:number_highlighted_sections`: "P4 has at least 2 highlighted parts, such as \*this\*."
- `startend:end_checker`: "P8 ends with the phrase *and that is the key point*."
- `startend:quotation`: "P6 is wrapped in double quotation marks."
- `change_case:capital_word_frequency`: "P3 has at least 3 words in ALL CAPITALS."
- `change_case:english_capital`: "P1 is in all capital letters."
- `change_case:english_lowercase`: "P3 is in all lowercase letters."
- `punctuation:no_comma`: "P5 has no commas."
- Double letters: "P10 has no words with double letters, such as *letter* or *book*."
- Person: "P4 is written in the second person."
- Number format: "P6 has at least 2 numbers. Spell out numbers below 10, and use numerals for 10 and above."
