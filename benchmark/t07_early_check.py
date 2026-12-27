# T07
# early check: does a model keep the P1 to P10 marks, and is the answer cut off at 8192 tokens?
# builds 1 rough mixed prompt (50 way 1 + 50 way 2 rules) and sends it to the smallest and the largest model
# the numbers are rough. the real ranges and clash rules come later (T08, T15, T16)

import json
import random
import re

from t02_caller import ask
from t01_config import RESULTS_DIR
from t04_topics import TOPICS
from t06_wording import FRAME, WAY1, WAY2
from t05_words import WORDS

random.seed(0)

# part 1 - way 1 rules: 20 use, 10 use n times, 10 do not use, 10 letters
words = random.sample(WORDS, 40)
rules = []
rules += [WAY1["word_use"].format(word=w) for w in words[:20]]
rules += [WAY1["word_count"].format(word=w, n=2) for w in words[20:30]]
rules += [WAY1["word_ban"].format(word=w) for w in words[30:40]]
rules += [WAY1["letter_count"].format(letter=l, n=15) for l in "qxzjkvwyfb"]

# part 2 - way 2 rules: 5 for each paragraph
# a few types that never go together in one paragraph (rough clash list, the real one is T15)
CLASH = [{"all_capitals", "all_lowercase"}, {"all_lowercase", "capital_words"},
         {"first_person", "second_person"}, {"quotes", "first_word"}, {"quotes", "bullets"}, {"quotes", "end_phrase"}]

# rough values for the {...} parts
FILL = {"relation": "at least", "n": 2, "word": "today", "phrase": "and that is the key point"}

for p in range(1, 11):
    picked = []
    for name in random.sample(list(WAY2), len(WAY2)):
        if not any({name, other} in CLASH for other in picked):
            picked.append(name)
        if len(picked) == 5:
            break
    rules += [WAY2[name].format(p=p, **FILL) for name in picked]

# part 3 - the prompt: frame + 100 shuffled, numbered rules
random.shuffle(rules)
prompt = FRAME.format(topic=TOPICS[0]) + "\n" + "\n".join(f"{i}. {r}" for i, r in enumerate(rules, 1))

# part 4 - send it to the smallest and the largest model, and check the answer
with open(RESULTS_DIR / "t07_early_check.jsonl", "w", encoding="utf-8") as f:
    for model_id in ["qwen/qwen3.5-9b", "nvidia/nemotron-3-ultra-550b-a55b"]:
        r = ask(model_id, prompt)
        r["prompt"] = prompt
        f.write(json.dumps(r) + "\n")
        # marks found at the start of a line, for example "P3:" or "**P3:**"
        marks = re.findall(r"^\W*P(\d+)\W*:", r["response"] or "", re.M)
        print(model_id, "| label:", r["label"], "| tokens:", r["answer_tokens"], "| marks:", marks)
