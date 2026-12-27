# T03: Model check

All 7 models passed. None needs a change to the plan.

## The 7 models

| Model | OpenRouter id | Open weights (Hugging Face) | License | Total size | Active size | Price in / out ($ per 1M tokens) |
|---|---|---|---|---|---|---|
| Qwen 3.5 9B | `qwen/qwen3.5-9b` | `Qwen/Qwen3.5-9B` | apache-2.0 | 9.7B | 9.7B (dense) | 0.083 / 0.122 |
| Qwen 3.5 27B | `qwen/qwen3.5-27b` | `Qwen/Qwen3.5-27B` | apache-2.0 | 27.8B | 27.8B (dense) | 0.26 / 2.60 |
| Qwen 3.5 122B | `qwen/qwen3.5-122b-a10b` | `Qwen/Qwen3.5-122B-A10B` | apache-2.0 | 125.1B | 10B | 0.26 / 2.08 |
| Qwen 3.5 397B | `qwen/qwen3.5-397b-a17b` | `Qwen/Qwen3.5-397B-A17B` | apache-2.0 | 403.4B | 17B | 0.45 / 3.00 |
| Nemotron 3 Nano | `nvidia/nemotron-3-nano-30b-a3b` | `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` | other (NVIDIA) | 31.6B | 3B | 0.06 / 0.24 |
| Nemotron 3 Super | `nvidia/nemotron-3-super-120b-a12b` | `nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-FP8` | other (NVIDIA) | 123.6B | 12B | 0.075 / 0.40 |
| Nemotron 3 Ultra | `nvidia/nemotron-3-ultra-550b-a55b` | `nvidia/NVIDIA-Nemotron-3-Ultra-550B-A55B-BF16` | other (NVIDIA) | 560.5B | 55B | 0.30 / 1.20 |

- **Open weights:** every Hugging Face page is public and not gated.
- **Total size:** the parameter count from Hugging Face. It is a little larger than the number in the name.
- **Active size:** from the model name (for example `a10b` = 10B active). Hugging Face does not list it.
- **Prices:** from OpenRouter's model list at the time of the check. Prices can change.

## Thinking test

Question: "A farmer has 17 sheep. All but 9 run away. How many are left? Answer with the number only."
Each model got it 3 times. All 21 answers were "9". Every answer is in `t03_model_check.jsonl`.

| Model | Thinking tokens: default | `{"enabled": False}` | `{"effort": "none"}` |
|---|---|---|---|
| Qwen 3.5 9B | 0 | 0 | 0 |
| Qwen 3.5 27B | 301 | 0 | 0 |
| Qwen 3.5 122B | 308 | 0 | 0 |
| Qwen 3.5 397B | 252 | 0 | 0 |
| Nemotron 3 Nano | 39 | 0 | 0 |
| Nemotron 3 Super | 35 | 0 | 0 |
| Nemotron 3 Ultra | 61 | 0 | 0 |

- 6 of 7 models think by default. So the run must always send the thinking-off setting.
- `{"enabled": False}` turns thinking off for all 7. It is now `REASONING` in `t01_config.py`, and `ask()` in `t02_caller.py` uses it by default.
- No model needs the "keep thinking on" rule.

## Availability

- All 21 calls returned an answer. There were no 429 errors and no other errors.
- Providers seen: PrimeIntellect, DeepInfra, Alibaba, StreamLake, Parasail, Nebius, Fireworks.
- Cost of the whole check: $0.0027.
