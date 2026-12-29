# T21
# small test run: 6 prompts (2 from each group) to the smallest and the largest model = 12 calls
# checks: answer length, cut-off and empty answers, the P1 to P10 marks, the cost and the time
# also shows the share of rules followed, as a first look (not a result)
# saves every answer in results/t21_test_run.jsonl
# run: python t21_test_run.py   (costs a few cents)

import json
import time

from t01_config import DATASETS_DIR, MAX_TOKENS, RESULTS_DIR
from t02_caller import ask
from t10_paragraphs import split
from t18_perfect import check_rule

# smallest and largest model (total size)
MODELS = ["qwen/qwen3.5-9b", "nvidia/nemotron-3-ultra-550b-a55b"]

# 2 prompts from each group: way1 (1, 2), way2 (101, 102), mixed (201, 202)
KEYS = [1, 2, 101, 102, 201, 202]

prompts = {}
with open(DATASETS_DIR / "benchmark.jsonl", encoding="utf-8") as f:
    for line in f:
        p = json.loads(line)
        if p["key"] in KEYS:
            prompts[p["key"]] = p

rows = []
with open(RESULTS_DIR / "t21_test_run.jsonl", "w", encoding="utf-8") as out:
    for model in MODELS:
        for key in KEYS:
            p = prompts[key]
            start = time.time()
            r = ask(model, p["prompt"])
            seconds = round(time.time() - start, 1)

            # P1 to P10 that are missing, and the share of rules followed
            _, missing = split(r.get("response"))
            followed = sum(check_rule(rule, r.get("response")) for rule in p["rules"])

            r.update(key=key, kind=p["kind"], seconds=seconds, missing=missing, followed=followed)
            out.write(json.dumps(r) + "\n")
            out.flush()
            rows.append(r)
            print(f"{model} | prompt {key} ({p['kind']}) | {r['label']} | {r.get('answer_tokens')} tokens | "
                  f"missing {missing} | {followed}/100 followed | {seconds} s | ${r.get('cost', 0):.4f}")

# summary
print()
print(f"calls: {len(rows)}")
print(f"labels: ok {sum(r['label'] == 'ok' for r in rows)}, empty {sum(r['label'] == 'empty' for r in rows)}, "
      f"cut off {sum(r['label'] == 'cut_off' for r in rows)}, api error {sum(r['label'] == 'api_error' for r in rows)}")
print(f"longest answer: {max(r.get('answer_tokens') or 0 for r in rows)} of {MAX_TOKENS} tokens")
print(f"answers with a missing P mark: {sum(bool(r['missing']) for r in rows)}")
print(f"total cost: ${sum(r.get('cost', 0) for r in rows):.4f}")
print(f"total time: {sum(r['seconds'] for r in rows):.0f} s, slowest call: {max(r['seconds'] for r in rows)} s")
print("saved results/t21_test_run.jsonl")

# result of the last run:
# qwen/qwen3.5-9b | prompt 1 (way1) | ok | 313 tokens | missing [] | 25/100 followed | 4.2 s | $0.0002
# qwen/qwen3.5-9b | prompt 2 (way1) | ok | 269 tokens | missing [] | 35/100 followed | 1.4 s | $0.0003
# qwen/qwen3.5-9b | prompt 101 (way2) | ok | 525 tokens | missing [] | 62/100 followed | 3.0 s | $0.0001
# qwen/qwen3.5-9b | prompt 102 (way2) | cut_off | 8192 tokens | missing [10] | 48/100 followed | 26.0 s | $0.0012
# qwen/qwen3.5-9b | prompt 201 (mixed) | cut_off | 8192 tokens | missing [] | 72/100 followed | 9.4 s | $0.0012
# qwen/qwen3.5-9b | prompt 202 (mixed) | cut_off | 8192 tokens | missing [2, 3, 4, 5, 6, 7, 8, 9, 10] | 22/100 followed | 8.1 s | $0.0012
# nvidia/nemotron-3-ultra-550b-a55b | prompt 1 (way1) | ok | 594 tokens | missing [] | 39/100 followed | 3.5 s | $0.0012
# nvidia/nemotron-3-ultra-550b-a55b | prompt 2 (way1) | ok | 962 tokens | missing [] | 61/100 followed | 7.5 s | $0.0016
# nvidia/nemotron-3-ultra-550b-a55b | prompt 101 (way2) | ok | 767 tokens | missing [] | 80/100 followed | 3.8 s | $0.0015
# nvidia/nemotron-3-ultra-550b-a55b | prompt 102 (way2) | ok | 673 tokens | missing [] | 74/100 followed | 6.2 s | $0.0018
# nvidia/nemotron-3-ultra-550b-a55b | prompt 201 (mixed) | ok | 1993 tokens | missing [1, 3, 5, 6] | 68/100 followed | 11.3 s | $0.0044
# nvidia/nemotron-3-ultra-550b-a55b | prompt 202 (mixed) | ok | 846 tokens | missing [1, 2, 4, 6, 8, 9] | 28/100 followed | 6.7 s | $0.0021
#
# calls: 12
# labels: ok 9, empty 0, cut off 3, api error 0
# longest answer: 8192 of 8192 tokens
# answers with a missing P mark: 4
# total cost: $0.0168
# total time: 91 s, slowest call: 26.0 s
# saved results/t21_test_run.jsonl
