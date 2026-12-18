# Task 009
# Checks that score.py handles bad answers: no crash, every instruction failed, label kept.

from config import MODELS
from generate import load_prompts
from score import score_one

# 1 model and 1 of our k=5 prompts to test with
model = MODELS[0]
p = next(p for p in load_prompts() if p["source"] == "pilot" and p["k"] == 5)

# 1. an empty answer gives k failed rows (not a crash), labeled "empty"
rows = score_one(model, p, {"response": "", "label": "empty"})
assert len(rows) == 5
assert not any(r["strict"] or r["loose"] for r in rows)
assert all(r["label"] == "empty" for r in rows)

# 2. no answer at all (None, after an api error) also gives k failed rows
rows = score_one(model, p, {"response": None, "label": "api_error"})
assert len(rows) == 5
assert not any(r["strict"] for r in rows)
assert all(r["label"] == "api_error" for r in rows)

# 3. a cut-off answer keeps its "cut_off" label, so it is not counted as a normal fail
rows = score_one(model, p, {"response": "a long answer that got cut", "label": "cut_off"})
assert all(r["label"] == "cut_off" for r in rows)

# 4. positions go 1, 2, 3, 4, 5 in the order of the instructions
assert [r["position"] for r in rows] == [1, 2, 3, 4, 5]

print("All score tests passed")
