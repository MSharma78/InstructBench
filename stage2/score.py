# Task 009 run in Task 013
# It has 3 parts, plus a small test file:
# 1. Load the answers of a model.
# 2. Score one answer and turn it into rows.
# 3. Main loop: all models, save scores/per_instruction.jsonl, print a summary.
# 4. test_score.py: an empty answer gives k failed rows, not a crash, and a cut-off answer keeps its label.

# Scores every saved answer with google's checker.
# Saves one row per instruction to scores/per_instruction.jsonl.

import json
import random
from pathlib import Path

from langdetect import DetectorFactory

from config import MODELS, SCORES_DIR
from generate import load_prompts, response_file
# importing registry lets python find google's ifeval code
from registry import instructions_registry  # noqa: F401
from instruction_following_eval import evaluation_lib

# fixes the language detector seed, so every run gives the same result
DetectorFactory.seed = 0


# Part 1
def load_answers(model):
    # the answers of 1 model: (source, key) -> saved record
    # if a prompt was tried more than once (after an api error), the last try wins
    answers = {}
    with open(response_file(model), encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            answers[(r["source"], r["key"])] = r
    return answers


# Part 2
def score_one(model, p, record):
    # checks 1 answer with google's checker. returns 1 row per instruction.
    # put the prompt in google's format
    inp = evaluation_lib.InputExample(
        key=p["key"],
        instruction_id_list=p["instruction_id_list"],
        prompt=p["prompt"],
        kwargs=p["kwargs"],
    )
    # no answer (empty or api error) becomes "", so google's checker marks every instruction as failed
    answers = {p["prompt"]: record["response"] or ""}
    # strict = the answer as it is | loose = also tries small clean-ups (for example without the first line)
    # same dice roll every time (google's letter checker picks a random letter for # and !)
    random.seed(0)
    strict = evaluation_lib.test_instruction_following_strict(inp, answers)
    random.seed(0)
    loose = evaluation_lib.test_instruction_following_loose(inp, answers)

    # one row for each instruction of the prompt
    rows = []
    for i, instruction in enumerate(p["instruction_id_list"]):
        rows.append({
            "model": model["name"],
            "size": model["size"],
            "family": model["family"],
            # pilot = our prompt | ifeval = google's real prompt
            "source": p["source"],
            "key": p["key"],
            "k": p["k"],
            "instruction": instruction,
            # where the instruction was in the list: 1 = first
            "position": i + 1,
            "strict": strict.follow_instruction_list[i],
            "loose": loose.follow_instruction_list[i],
            # ok, empty, cut_off or api_error (from generate.py)
            "label": record["label"],
        })
    return rows


# Part 3
def main():
    prompts = load_prompts()
    Path(SCORES_DIR).mkdir(exist_ok=True)
    rows = []

    for model in MODELS:
        # skip models that are switched off or have no answers yet
        if not model["run"] or not response_file(model).exists():
            continue
        answers = load_answers(model)
        missing = 0
        model_rows = []
        for p in prompts:
            record = answers.get((p["source"], p["key"]))
            # not answered yet (the run stopped early): count it, so it is never hidden
            if record is None:
                missing += 1
                continue
            model_rows += score_one(model, p, record)

        # summary: % of instructions followed (strict), and how many prompts have no answer yet
        passed = sum(r["strict"] for r in model_rows)
        percent = 100 * passed / len(model_rows) if model_rows else 0
        print(f"{model['name']}: {percent:.1f}% of instructions followed (strict), {missing} prompts not answered yet")
        rows += model_rows

    # save one row per line
    file = Path(SCORES_DIR) / "per_instruction.jsonl"
    with open(file, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"Saved {len(rows)} rows to {file}")


# runs main() only when i start this file, not when another file imports it
if __name__ == "__main__":
    main()
