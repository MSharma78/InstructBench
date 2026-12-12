# Task 011
# Small test run before the full run: 2 small models x 18 prompts = 36 calls (about 1 cent).
# Uses the real ask() from generate.py and score_one() from score.py, so it tests the real code.
# Saves the answers to responses_test/, so the real responses/ folder stays empty.

import json
import sys
from collections import Counter
from pathlib import Path

from config import K_LEVELS, MODELS
from generate import ask, load_prompts
from score import score_one

# the models to test: the names typed after the file name, for example: python test_run.py "Gemma 3 4B"
# with no names: the 2 smallest models (the most likely to ramble or give empty answers)
TEST_MODELS = sys.argv[1:] or ["Llama 3.2 3B", "Gemma 3 4B"]
OUT = Path("responses_test")

# the sample: 2 of our prompts for each k (12) + the first 6 of google's real prompts
prompts = load_prompts()
pilot = [p for p in prompts if p["source"] == "pilot"]
sample = [p for k in K_LEVELS for p in [q for q in pilot if q["k"] == k][:2]]
sample += [p for p in prompts if p["source"] == "ifeval"][:6]

OUT.mkdir(exist_ok=True)
for model in [m for m in MODELS if m["name"] in TEST_MODELS]:
    print(f"\n{model['name']}")
    records = []
    for p in sample:
        # 1 real call to openrouter
        record = ask(model, p)
        records.append(record)
        # one line per answer: where it came from, k, label, length, cost
        print(f"  {p['source']:6} k={p['k']:2}  {record['label']:9} {record['tokens']:5} tokens  ${record['cost']:.6f}")

    # save the answers, one per line
    file = OUT / (model["name"].replace(" ", "_").lower() + ".jsonl")
    with open(file, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")

    # the checks
    # 1. labels: how many ok, empty, cut_off, api_error
    labels = Counter(r["label"] for r in records)
    # 2. cost: did openrouter send a cost for every call? (the $20 stop needs it)
    cost = sum(r["cost"] for r in records)
    no_cost = sum(1 for r in records if not r["cost"])
    # 3. scoring: does score.py work on real answers?
    rows = [row for p, r in zip(sample, records) for row in score_one(model, p, r)]
    followed = 100 * sum(row["strict"] for row in rows) / len(rows)
    print(f"  labels: {dict(labels)}")
    print(f"  cost: ${cost:.4f} in total | calls with no cost sent: {no_cost}")
    print(f"  instructions followed (strict): {followed:.1f}%")
    print(f"  answers saved to {file}")
