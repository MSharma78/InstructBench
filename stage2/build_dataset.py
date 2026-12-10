# Task 006
# Part 1
# Builds the 300 prompts for Pilot Plan and saves it to datasets/pilot.jsonl
# Reason for using same seed: without fixed seed, it gives different prompts every time which breaks 3 things
# 1. if generate.py crashes and i build again, the prompts no longer match the answers i already saved
# 2. Due to different prompts and different results no one can replicate my study
# 3. Unfair comparisons later, if i add new model later, it would answer different prompts than first models did.

import json
import random
from pathlib import Path

from compose import build
from config import DATASETS_DIR, K_LEVELS, PROMPTS_PER_K, SEED

# same seed = same prompts on every build
random.seed(SEED)

prompts=[]
seen = set() # prompt texts made so far
key = 1 
for k in K_LEVELS:
    made = 0
    while made < PROMPTS_PER_K:
        p = build(k, key)
        # throw away a prompt we already have
        if p["prompt"] in seen:
            continue
        seen.add(p["prompt"])
        prompts.append(p)
        key += 1
        made += 1

# Part 2: Saving the prompts

# save one prompt per line (same format as Google's input_data.jsonl)
file = Path(DATASETS_DIR) / "pilot.jsonl"
with open(file, "w", encoding="utf-8") as f:
    for p in prompts:
        f.write(json.dumps(p) + "\n")
print(f"Saved {len(prompts)} prompts to {file}")