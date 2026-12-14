# Instruct-Bench

How many instructions can an LLM follow at once, and do bigger models follow more?

I did this in 2 stages:

1. **Stage 1:** I replicated the [IFEval benchmark](https://arxiv.org/abs/2311.07911) (Google, 2023) on 3 open-weight models.
2. **Stage 2:** I built 300 new prompts with 1, 2, 3, 5, 8 or 13 instructions each, and tested 5 models from 2 families.

IFEval checks if a model follows instructions like "write in all lowercase" or "use at least 300 words". Google's code checks every answer, so no human or LLM judge is needed.

**Full report:** [`docs/report.md`](docs/report.md)

---

## Stage 2: How many instructions at once?

### Models

5 open-weight models from 2 families, all through [OpenRouter](https://openrouter.ai): Llama 3.1 8B, Llama 3.3 70B, Gemma 3 4B, Gemma 3 12B, Gemma 3 27B.

Each model answered 841 prompts: my 300 plus Google's 541. Total cost: $0.64.

### Main findings

- **Every model can follow only about 3 to 4 instructions at once.** Past that, it fully follows fewer than half of the prompts. At 13 instructions, it fully follows 0% to 4%.
- **Bigger models do better, but slowly.** Llama 8B → 70B raises this from 3.0 to 4.2 instructions. Gemma 4B → 27B raises it from 3.4 to 4.2.
- **Instructions get in each other's way.** At 13 instructions, models follow 6 to 17 points fewer than their single-instruction skill predicts.
- **Length rules are dropped first.** Keyword rules hold best.
- **No "lost in the middle".** Only Llama 3.3 70B misses its first instructions more often.
- **My prompts are fair.** At 1 to 3 instructions, they score within 2.4 points of Google's prompts for every model.

![Both scores for every model and k](stage2/figures/1_heatmap.png)

### Run

```bash
cd stage2
python run_pilot.py              # score, check, analyze, draw figures (free)
python run_pilot.py --generate   # also ask the models (costs money)
python run_pilot.py --rebuild    # also rebuild the 300 prompts (same seed, same prompts)
```

A full rerun gives every file exactly the same.

### Files

All files below are in `stage2/`.

| File | What it does |
|------|--------------|
| `config.py` | Model list and settings. |
| `registry.py`, `conflict.py`, `topics.py` | The 25 instruction types, which ones clash, and the 60 topics. |
| `compose.py`, `build_dataset.py` | Build the 300 prompts. Saves `datasets/pilot.jsonl`. |
| `perfect.py`, `test_prompts.py` | Prove that no prompt is impossible. |
| `generate.py` | Asks the models. Saves `responses/`. |
| `score.py` | Scores every instruction. Saves `scores/per_instruction.jsonl`. |
| `check.py` | Compares my prompts with Google's (fairness check). |
| `analyze.py` | The 7 analyses. Saves `results/`. |
| `figures.py` | The 8 figures. Saves `figures/`. |
| `run_pilot.py` | Runs everything with one command. |

---

## Stage 1: IFEval replication

### Results

541 prompts per model. An empty answer counts as a fail.

| Model | OpenRouter ID | Pass | Fail | No answer | Pass rate |
|-------|---------------|------|------|-----------|-----------|
| Llama 3.3 70B | `meta-llama/llama-3.3-70b-instruct` | 477 | 64 | 0 | **88.2%** |
| Gemma 4 26B | `google/gemma-4-26b-a4b-it` | 469 | 72 | 0 | **86.7%** |
| Qwen 3.5 27B | `qwen/qwen3.5-27b` | 297 | 26 | 218 | **54.9%** |

Qwen looked like the winner at first (92%). But it gave no answer for 218 prompts, and my scoring script skipped them. When I counted them as fails, Qwen dropped to 54.9%. Details: [`BENCHMARK_REPORT_CORRECTED.md`](ifeval-replication/BENCHMARK_REPORT_CORRECTED.md).

Total cost: about $14.97.

### Run

```bash
cd ifeval-replication
python generate.py             # get the answers (resumes if it stops)
python score.py                # score them
python compare.py              # print the table
python failure_analysis.py     # optional: which instructions each model failed
```

### Files

All files below are in `ifeval-replication/`.

| File | What it does |
|------|--------------|
| `config.py` | The model list. |
| `generate.py` | Gets the answers. Saves them in `responses/`. |
| `score.py` | Scores the answers. Saves `scores/scores.json`. |
| `compare.py` | Prints the table. Saves `scores/comparison.csv`. |
| `failure_analysis.py` | Writes `FAILURE_ANALYSIS.md`. |
| `download_ifeval.sh` | One-time setup. Gets the IFEval code. |
| `ARCHITECTURE.md` | How the code works. |
| `BENCHMARK_REPORT.md` | My first report. Wrong: it skipped Qwen's empty answers. |
| `BENCHMARK_REPORT_CORRECTED.md` | The corrected report. |

### Known issues

- In the first run, 2 Qwen API calls failed. I ran them again, and Qwen gave empty answers for both.
- `max_tokens` is 1024, so a long answer can get cut off. (Stage 2 uses 4096.)

---

## Bugs I found in Google's IFEval

I found 4 bugs in Google's IFEval code. Two of them can make a prompt impossible to pass. Details: [`docs/google-ifeval-bugs.md`](docs/google-ifeval-bugs.md).

## Setup

Both stages use the same setup.

```bash
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python -c "import nltk; nltk.download('punkt_tab')"   # data the IFEval checkers need
cp .env.example .env           # then add your OPENROUTER_API_KEY
cd ifeval-replication
bash download_ifeval.sh        # gets the official IFEval code and prompts
```

## References

- [IFEval paper](https://arxiv.org/abs/2311.07911) (Zhou et al., 2023)
- [Official IFEval code](https://github.com/google-research/google-research/tree/master/instruction_following_eval)
