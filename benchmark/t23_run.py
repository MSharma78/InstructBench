# T23
# full run: sends the 300 prompts to 1 model and saves the answers in responses/<model>.jsonl
# 1 model for each run, so each run can be checked before the next
#   python t23_run.py "Qwen 3.5 9B"        -> all prompts of this model that are not done yet
#   python t23_run.py "Qwen 3.5 9B" 20     -> only the next 20 (a small first batch)
# resume: a prompt that already has an answer is skipped, so a stop loses nothing
# api errors do not count as done, so the next run tries them again
# stops when the cost of all models together reaches MAX_COST, or after 10 empty answers in a row
# reused from bench/generate.py (parts 4 and 5)
# T25: the 3 GPT models run with this file too, with their default settings (no temperature,
# no thinking setting) and GPT_MAX_TOKENS, for example: python t23_run.py "GPT-6 Luna"

import json
import sys
import time

from t01_config import DATASETS_DIR, GPT_MAX_TOKENS, GPT_MODELS, MAX_COST, MODELS, RESPONSES_DIR
from t02_caller import ask


# the 6 open models and the 3 GPT models
ALL_MODELS = MODELS + GPT_MODELS


def response_file(model):
    # 1 answer file for each model, for example responses/qwen_3.5_9b.jsonl
    return RESPONSES_DIR / (model["name"].replace(" ", "_").lower() + ".jsonl")


def load_done(model):
    # the keys this model already answered, and what its answers cost so far
    done, cost = set(), 0
    file = response_file(model)
    if file.exists():
        with open(file, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                cost += r.get("cost") or 0
                if r["label"] != "api_error":
                    done.add(r["key"])
    return done, cost


if len(sys.argv) < 2:
    print('Usage: python t23_run.py "<model name>" [batch size]')
    print("Models:", [m["name"] for m in ALL_MODELS])
    sys.exit()

name = sys.argv[1]
batch = int(sys.argv[2]) if len(sys.argv) > 2 else None
model = next((m for m in ALL_MODELS if m["name"] == name), None)
if model is None:
    print(f"Unknown model: {name}. Models: {[m['name'] for m in ALL_MODELS]}")
    sys.exit()

prompts = [json.loads(line) for line in open(DATASETS_DIR / "benchmark.jsonl", encoding="utf-8")]

# what all models spent so far, so MAX_COST covers the whole run
spent = sum(load_done(m)[1] for m in ALL_MODELS)
done, _ = load_done(model)
todo = [p for p in prompts if p["key"] not in done]
if batch:
    todo = todo[:batch]
print(f"{name}: {len(done)} done, {len(todo)} in this run, ${spent:.4f} spent so far (limit ${MAX_COST})")

empties = 0
# "a" adds to the end of the file, so old answers stay
with open(response_file(model), "a", encoding="utf-8") as f:
    for i, p in enumerate(todo, 1):
        if spent >= MAX_COST:
            print(f"Stopped: spent ${spent:.2f}, the limit is ${MAX_COST}")
            break

        start = time.time()
        if model["family"] == "gpt":
            # GPT: default settings, nothing sent for temperature and thinking, higher limit (T24)
            r = ask(model["id"], p["prompt"], max_tokens=GPT_MAX_TOKENS, reasoning=None, temperature=None)
        else:
            r = ask(model["id"], p["prompt"])
        r.update(key=p["key"], kind=p["kind"], seconds=round(time.time() - start, 1))
        f.write(json.dumps(r) + "\n")
        # save to disk now, so a crash loses nothing
        f.flush()
        spent += r.get("cost") or 0

        print(f"{i}/{len(todo)} prompt {p['key']} | {r['label']} | {r.get('answer_tokens')} tokens | "
              f"{r['seconds']} s | ${spent:.4f}")

        # 10 empty answers in a row: something is wrong (like Qwen in Stage 1)
        empties = empties + 1 if r["label"] == "empty" else 0
        if empties >= 10:
            print(f"Stopped: 10 empty answers in a row. Check {name}.")
            break

done, cost = load_done(model)
print(f"Done for now: {name} has {len(done)} of {len(prompts)} answers, ${cost:.4f} for this model.")
