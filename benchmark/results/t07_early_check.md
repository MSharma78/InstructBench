# T07: Early check

1 rough mixed prompt (50 Way 1 + 50 Way 2 rules, 5 for each paragraph) on topic 1, "how rainbows form".
The prompt and both answers are in `t07_early_check.jsonl`.

| Model | Label | Answer tokens | P marks found | Cost |
|---|---|---|---|---|
| Qwen 3.5 9B (smallest) | ok | 260 | P1 to P10, in order | $0.0002 |
| Nemotron 3 Ultra 550B (largest) | ok | 391 | P1 to P10, in order | $0.0018 |

## Result

- **Check 1, P marks: passed.** Both models started every paragraph with `P1:` to `P10:`, in order, with no bold or other marks.
- **Check 2, token limit: passed.** The longest answer used 391 of 8,192 tokens. No answer was cut off.
- The token limit stays at 8,192. A higher limit costs nothing extra, because we pay only for the tokens a model writes.

## Notes for later tasks

- Both models wrote very short paragraphs, often 1 sentence. Qwen 3.5 9B left out most of the Way 1 words.
- Rules like "quotes" were written as `P1: "..."`, with the quote marks after the P mark. This matches the design.
- Nemotron 3 Ultra wrote some text about the rules inside the essay, for example "NO DOUBLE LETTERS HERE". The checkers score this text like any other text.
