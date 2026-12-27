# T03
# model check: can each model turn thinking off?
# sends 1 short question 3 times to each model, with 3 thinking settings
# saves every answer in results/t03_model_check.jsonl
# (open weights, sizes and prices are in results/t03_models.md)

import json

from t02_caller import ask
from t01_config import MODELS, RESULTS_DIR

QUESTION = "A farmer has 17 sheep. All but 9 run away. How many are left? Answer with the number only."

# None = the model's own default
SETTINGS = {
    "default": None,
    "enabled_false": {"enabled": False},
    "effort_none": {"effort": "none"},
}

with open(RESULTS_DIR / "t03_model_check.jsonl", "w", encoding="utf-8") as f:
    for model in MODELS:
        for name, reasoning in SETTINGS.items():
            # 3000 tokens is enough for this question
            r = ask(model["id"], QUESTION, max_tokens=3000, reasoning=reasoning)
            r["setting"] = name
            f.write(json.dumps(r) + "\n")
            # thinking tokens should be 0 when thinking is off
            print(model["name"], name, "thinking:", r.get("thinking_tokens"))
