# TASK-007: checks that no prompt is impossible, using fake perfect answers.
# For each prompt, perfect.py tries to write an answer that passes every rule.
# If no answer passes, the prompt is impossible and gets saved to impossible.jsonl.
# No model and no API: everything runs on my laptop, for free.

import json
import random

from langdetect import DetectorFactory

import compose
from config import K_LEVELS
# importing registry lets python find google's ifeval code
from registry import instructions_registry  # noqa: F401
from instruction_following_eval import evaluation_lib
from perfect import write_answer

# fixes the language detector seed, so every run gives the same result
DetectorFactory.seed = 0


def passes(record, text):
    # True if google's checker says the fake answer follows every instruction of the prompt
    # put the prompt in google's format
    inp = evaluation_lib.InputExample(
        key=record["key"],
        instruction_id_list=record["instruction_id_list"],
        prompt=record["prompt"],
        kwargs=record["kwargs"],
    )
    # same dice roll every time (google's letter checker picks a random letter for # and !)
    random.seed(0)
    # strict check, the same one we use for the real model answers
    output = evaluation_lib.test_instruction_following_strict(inp, {record["prompt"]: text})
    return output.follow_all_instructions


def possible(record):
    # tries many answer sizes, short to long. True as soon as one fake answer passes.
    # s: instruction type -> its settings
    s = dict(zip(record["instruction_id_list"], record["kwargs"]))
    # 10 sentence counts x 7 sentence lengths x with or without full stops = 140 tries
    for sentences in [1, 2, 3, 5, 8, 12, 16, 20, 25, 30]:
        for words_each in [1, 3, 6, 12, 25, 60, 120]:
            for dot in (True, False):
                text = write_answer(s, sentences, words_each, dot)
                if text and passes(record, text):
                    return True
    # no size worked: the prompt is impossible
    return False


# 1,000 extra test prompts made by compose.py (seed 1, not saved)
random.seed(1)
records = [compose.build(K_LEVELS[i % len(K_LEVELS)], i) for i in range(1000)]
# + our 300 real prompts from the dataset
with open("datasets/pilot.jsonl", encoding="utf-8") as f:
    records += [json.loads(line) for line in f]

# keep the prompts that no fake answer could pass
impossible = [r for r in records if not possible(r)]
print(f"Tested {len(records)} prompts. Impossible: {len(impossible)}")

# save them, so i can see which rules do not fit together
with open("impossible.jsonl", "w", encoding="utf-8") as f:
    for r in impossible:
        f.write(json.dumps(r) + "\n")
