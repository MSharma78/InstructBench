# T19
# builds the real 300 prompts and saves them in datasets/benchmark.jsonl
#   prompts 1 to 100     way1   (100 way 1 rules)
#   prompts 101 to 200   way2   (100 way 2 rules, 10 for each paragraph)
#   prompts 201 to 300   mixed  (50 way 1 + 50 way 2 rules)
# topic 1 is in prompts 1, 101 and 201, topic 2 in prompts 2, 102 and 202, and so on
# fixed seed (SEED in t01_config.py), so a rerun gives the same file
# then 2 checks: the perfect-answer test (t18) passes all 300, and a rerun gives the same prompts
# run: python t19_dataset.py

import json
import random

from t01_config import DATASETS_DIR, RESULTS_DIR, SEED
from t04_topics import TOPICS
from t17_builder import build
from t18_perfect import check_rule, perfect

KINDS = ["way1", "way2", "mixed"]


def make_all():
    """Builds the 300 prompts in order. 1 random generator for all, so the result depends only on SEED."""
    rng = random.Random(SEED)
    prompts = []
    for g, kind in enumerate(KINDS):
        for t, topic in enumerate(TOPICS):
            number = g * 100 + t + 1
            prompts.append(build(number, kind, topic, rng))
    return prompts


if __name__ == "__main__":
    prompts = make_all()

    # save: 1 prompt on each line
    with open(DATASETS_DIR / "benchmark.jsonl", "w", encoding="utf-8") as f:
        for p in prompts:
            f.write(json.dumps(p) + "\n")
    print(f"saved datasets/benchmark.jsonl: {len(prompts)} prompts")

    # check 1: the perfect-answer test passes every rule of every prompt
    failed = []
    for p in prompts:
        essay = perfect(p)
        failed += [(p["key"], r) for r in p["rules"] if not check_rule(r, essay)]
    passed = len({p["key"] for p in prompts} - {key for key, _ in failed})
    print(f"perfect-answer test: {passed} of {len(prompts)} prompts passed, {len(failed)} failed rules")

    # check 2: a rerun gives exactly the same prompts
    same = make_all() == prompts
    print(f"rerun gives the same prompts: {same}")

    # check 3: the counts match the design
    kinds = [p["kind"] for p in prompts]
    topics_ok = all(prompts[i]["topic"] == prompts[i + 100]["topic"] == prompts[i + 200]["topic"] for i in range(100))
    print(f"way1 = {kinds.count('way1')}, way2 = {kinds.count('way2')}, mixed = {kinds.count('mixed')}, "
          f"every topic once in each group: {topics_ok}")

    # summary for the record
    with open(RESULTS_DIR / "t19_dataset.md", "w", encoding="utf-8") as f:
        f.write("\n".join([
            "# T19: The 300 prompts", "",
            "Made by `python t19_dataset.py`. The prompts are in `datasets/benchmark.jsonl`.", "",
            f"- Prompts: {len(prompts)} (way1 {kinds.count('way1')}, way2 {kinds.count('way2')}, mixed {kinds.count('mixed')})",
            f"- Every topic once in each group: {topics_ok}",
            f"- Seed: {SEED}",
            f"- Perfect-answer test: {passed} of {len(prompts)} prompts passed, {len(failed)} failed rules",
            f"- Rerun gives the same prompts: {same}",
        ]) + "\n")
    print("saved results/t19_dataset.md")

# result of the last run:
# saved datasets/benchmark.jsonl: 300 prompts
# perfect-answer test: 300 of 300 prompts passed, 0 failed rules
# rerun gives the same prompts: True
# way1 = 100, way2 = 100, mixed = 100, every topic once in each group: True
# saved results/t19_dataset.md
