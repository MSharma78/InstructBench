# T24
# check the 3 GPT models before their 2 runs in T25
# part 1: 1 short question with 6 settings -> which temperature and thinking settings does each model accept?
# part 2: prompts 1, 101 and 201 with the default setting and a high token limit -> how much does each model think?
# saves every call in results/t24_gpt_check.jsonl
#   python t24_gpt_check.py

import json

from t01_config import DATASETS_DIR, GPT_MODELS, RESULTS_DIR
from t02_caller import client

QUESTION = "A farmer has 17 sheep. All but 9 run away. How many are left? Answer with the number only."

# part 1 settings: (temperature, reasoning). None = not sent, so the provider's own default is used
SETTINGS = {
    "default": (None, None),
    "temp_0": (0, None),
    "enabled_false": (0, {"enabled": False}),
    "effort_none": (0, {"effort": "none"}),
    "effort_minimal": (0, {"effort": "minimal"}),
    "effort_low": (0, {"effort": "low"}),
}

# part 2: 1 prompt of each kind (way1, way2, mixed)
TEST_KEYS = [1, 101, 201]
# high limit for part 2 only, so no answer is cut off and all thinking can be counted
HIGH_TOKENS = 64000


def try_once(model_id, prompt, max_tokens, temperature, reasoning):
    """Sends 1 prompt 1 time. A setting the model does not accept comes back as an error."""
    record = {"model": model_id, "temperature": temperature, "reasoning": reasoning}

    # require_parameters = only use a provider that accepts every setting we send,
    # so an unaccepted setting gives an error and is not dropped silently
    extra = {"usage": {"include": True}, "provider": {"require_parameters": True}}
    if reasoning is not None:
        extra["reasoning"] = reasoning
    args = {"model": model_id, "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens, "extra_body": extra}
    if temperature is not None:
        args["temperature"] = temperature

    # 1 try only: here an error is a result, not a problem to retry
    try:
        reply = client.chat.completions.create(**args)
    except Exception as error:
        record.update(label="error", error=str(error))
        return record

    choice, usage = reply.choices[0], reply.usage
    details = usage.completion_tokens_details
    record.update(
        label="cut_off" if choice.finish_reason == "length" else "ok",
        response=choice.message.content,
        finish_reason=choice.finish_reason,
        provider=getattr(reply, "provider", None),
        prompt_tokens=usage.prompt_tokens,
        # answer_tokens counts the thinking tokens too
        answer_tokens=usage.completion_tokens,
        thinking_tokens=(details.reasoning_tokens or 0) if details else 0,
        cost=getattr(usage, "cost", 0),
    )
    return record


# the 3 test prompts from the dataset
prompts = {}
with open(DATASETS_DIR / "benchmark.jsonl", encoding="utf-8") as f:
    for line in f:
        p = json.loads(line)
        if p["key"] in TEST_KEYS:
            prompts[p["key"]] = p["prompt"]

total = 0
with open(RESULTS_DIR / "t24_gpt_check.jsonl", "w", encoding="utf-8") as f:
    for model in GPT_MODELS:
        # part 1: which settings work?
        for name, (temperature, reasoning) in SETTINGS.items():
            r = try_once(model["id"], QUESTION, 3000, temperature, reasoning)
            r.update(part=1, setting=name)
            f.write(json.dumps(r) + "\n")
            total += r.get("cost") or 0
            print(model["name"], name, r["label"], "thinking:", r.get("thinking_tokens"), r.get("error", "")[:120])

        # part 2: how much thinking on real prompts with the default setting?
        for key in TEST_KEYS:
            r = try_once(model["id"], prompts[key], HIGH_TOKENS, None, None)
            r.update(part=2, setting="default", key=key)
            f.write(json.dumps(r) + "\n")
            total += r.get("cost") or 0
            print(model["name"], "prompt", key, r["label"], "thinking:", r.get("thinking_tokens"),
                  "answer:", r.get("answer_tokens"), r.get("error", "")[:120])

print(f"cost ${total:.4f}")
