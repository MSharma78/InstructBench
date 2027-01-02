# T26
# scores every answer: checks all 100 rules of each answer with check_rule (T18)
# 1 row per rule, so 1 answer = 100 rows and 1 model = 30,000 rows
# 1 file per model in scores/, same name as its answer file, for example scores/gpt-6_luna.jsonl
# row: model, key, kind, number (1-100), way (way1 or way2 rule), rule (the exact sentence), passed, reason
# reason for a failed rule: "empty answer", "missing paragraph" or "rule not met". null when passed
# cut-off answers are scored as written (T27)
#   python t26_score.py

import json

from t01_config import DATASETS_DIR, GPT_MODELS, MODELS, RESPONSES_DIR, SCORES_DIR
from t10_paragraphs import split
from t17_builder import text
from t18_perfect import check_rule

# the 6 open models and the 3 GPT models
ALL_MODELS = MODELS + GPT_MODELS


def file_name(model):
    # same name as in t23_run.py, for example gpt-6_luna.jsonl
    return model["name"].replace(" ", "_").lower() + ".jsonl"


def reason(rule, answer, missing):
    # why a rule failed
    if not answer or not answer.strip():
        return "empty answer"
    # a way 2 rule whose paragraph has no P mark
    if "p" in rule and rule["p"] in missing:
        return "missing paragraph"
    return "rule not met"


prompts = {}
with open(DATASETS_DIR / "benchmark.jsonl", encoding="utf-8") as f:
    for line in f:
        p = json.loads(line)
        prompts[p["key"]] = p

for model in ALL_MODELS:
    answers = [json.loads(line) for line in open(RESPONSES_DIR / file_name(model), encoding="utf-8")]
    # each model must have 300 answers, 1 per prompt
    assert sorted(a["key"] for a in answers) == sorted(prompts), model["name"]

    passed_all = 0
    with open(SCORES_DIR / file_name(model), "w", encoding="utf-8") as f:
        for a in sorted(answers, key=lambda a: a["key"]):
            p = prompts[a["key"]]
            answer = a["response"]
            _, missing = split(answer or "")

            for number, rule in enumerate(p["rules"], 1):
                sentence = text(rule)
                # the sentence must be the same as in the prompt the model saw
                assert f"{number}. {sentence}" in p["prompt"], (a["key"], number)

                passed = check_rule(rule, answer)
                passed_all += passed
                row = {
                    "model": model["name"],
                    "key": a["key"],
                    "kind": p["kind"],
                    "number": number,
                    "way": "way2" if "p" in rule else "way1",
                    "rule": sentence,
                    "passed": passed,
                    "reason": None if passed else reason(rule, answer, missing),
                }
                f.write(json.dumps(row) + "\n")

    rows = len(answers) * 100
    print(f"{model['name']}: {rows} rows, {passed_all} passed ({passed_all / rows:.1%})")
