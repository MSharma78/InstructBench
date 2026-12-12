# Task 013
# Fairness check: are our new prompts as fair as google's real ifeval prompts?
# For each model, at k = 1, 2, 3 only (google's prompts have at most 3 instructions):
#   % of instructions followed on our prompts vs on google's prompts.
# Difference 5 points or less = pass. More = look for a bug in the prompt builder (compose.py).
# Reads scores/per_instruction.jsonl (made by score.py). No model calls, free.

import json
from pathlib import Path

from config import MODELS, SCORES_DIR

# the allowed difference, in points (for example 80% vs 84% = 4 points = pass)
MARGIN = 5

# read all rows, keep only k = 1, 2, 3
rows = []
with open(Path(SCORES_DIR) / "per_instruction.jsonl", encoding="utf-8") as f:
    for line in f:
        r = json.loads(line)
        if r["k"] <= 3:
            rows.append(r)


def percent(model, source):
    # % of instructions followed (strict) by 1 model on 1 source (pilot = ours, ifeval = google's)
    picked = [r["strict"] for r in rows if r["model"] == model and r["source"] == source]
    return 100 * sum(picked) / len(picked), len(picked)


print(f"{'Model':15} {'Ours':>12} {'Google':>12} {'Diff':>6}  Result")
all_pass = True
for model in [m["name"] for m in MODELS]:
    # skip models with no rows (switched off or not run yet)
    if not any(r["model"] == model for r in rows):
        continue
    ours, n_ours = percent(model, "pilot")
    google, n_google = percent(model, "ifeval")
    # the difference, always positive (for example 78 vs 82 = 4)
    diff = abs(ours - google)
    result = "pass" if diff <= MARGIN else "FAIL"
    if result == "FAIL":
        all_pass = False
    # the number in brackets = how many instructions the % is made of
    print(f"{model:15} {ours:5.1f}% ({n_ours:3}) {google:5.1f}% ({n_google:3}) {diff:5.1f}  {result}")

print()
print("All models pass: our prompts are fair." if all_pass else "Some models fail: check compose.py for a bug.")


# Result: first run, 5 open models (TASK-013)
# Model                   Ours       Google   Diff  Result
# Llama 3.1 8B     83.3% (300)  81.7% (834)   1.7  pass
# Llama 3.3 70B    90.3% (300)  92.7% (834)   2.4  pass
# Gemma 3 4B       82.3% (300)  84.7% (834)   2.3  pass
# Gemma 3 12B      87.7% (300)  87.6% (834)   0.0  pass
# Gemma 3 27B      90.0% (300)  88.1% (834)   1.9  pass
#
# All models pass: our prompts are fair.
# biggest difference 2.4 points. ours higher for 2 models, google's higher for 3: no bias one way.
