# Task 010
# Checks that every model in config.py is still on OpenRouter, with its price.
# Prints a table. The table from the first check is saved at the end of this file, as a record.
# Free: it reads OpenRouter's public model list. No API key, no model calls.

import json
import urllib.request

from config import MODELS
from generate import load_prompts

# OpenRouter's public list of all models, with prices and settings
with urllib.request.urlopen("https://openrouter.ai/api/v1/models") as reply:
    available = {m["id"]: m for m in json.load(reply)["data"]}

# rough cost per model for all prompts: average prompt length in, 400 to 1,200 tokens out
prompts = load_prompts()
tokens_in = sum(len(p["prompt"].split()) * 1.3 for p in prompts) / len(prompts)

lines = [
    "| Model | OpenRouter ID | Available | $ per M tokens (in / out) | temperature | max_tokens | Run now | Est. cost (all prompts) |",
    "|---|---|---|---|---|---|---|---|",
]
total_low = total_high = 0
for model in MODELS:
    m = available.get(model["id"])
    # model is gone from OpenRouter
    if m is None:
        lines.append(f"| {model['name']} | `{model['id']}` | **NO** | - | - | - | {model['run']} | - |")
        continue
    # prices are per token, so x 1,000,000 gives $ per million tokens
    price_in = float(m["pricing"]["prompt"]) * 1_000_000
    price_out = float(m["pricing"]["completion"]) * 1_000_000
    # does the model accept the settings generate.py sends?
    settings = m.get("supported_parameters", [])
    low = len(prompts) * (tokens_in * price_in + 400 * price_out) / 1_000_000
    high = len(prompts) * (tokens_in * price_in + 1200 * price_out) / 1_000_000
    if model["run"]:
        total_low += low
        total_high += high
    lines.append(
        f"| {model['name']} | `{model['id']}` | yes | {price_in:.2f} / {price_out:.2f} "
        f"| {'temperature' in settings} | {'max_tokens' in settings} | {model['run']} | ${low:.2f} to ${high:.2f} |"
    )

lines += ["", f"Total for the models with run = True: about ${total_low:.2f} to ${total_high:.2f} ({len(prompts)} prompts each)."]

# show the table
print("\n".join(lines))


# Record: first check, before the pilot run
# | Model | OpenRouter ID | Available | $ per M tokens (in / out) | temperature | max_tokens | Run now | Est. cost (all prompts) |
# |---|---|---|---|---|---|---|---|
# | Llama 3.2 3B | `meta-llama/llama-3.2-3b-instruct` | yes | 0.05 / 0.33 | True | True | True | $0.11 to $0.34 |
# | Llama 3.1 8B | `meta-llama/llama-3.1-8b-instruct` | yes | 0.05 / 0.08 | True | True | True | $0.03 to $0.08 |
# | Llama 3.3 70B | `meta-llama/llama-3.3-70b-instruct` | yes | 0.59 / 0.79 | True | True | True | $0.30 to $0.83 |
# | Gemma 3 4B | `google/gemma-3-4b-it` | yes | 0.05 / 0.10 | True | True | True | $0.04 to $0.10 |
# | Gemma 3 12B | `google/gemma-3-12b-it` | yes | 0.05 / 0.15 | True | True | True | $0.05 to $0.15 |
# | Gemma 3 27B | `google/gemma-3-27b-it` | yes | 0.08 / 0.16 | True | True | True | $0.06 to $0.17 |
# | GPT-5.1 | `openai/gpt-5.1` | yes | 1.25 / 10.00 | False | True | False | $3.44 to $10.17 |
# | Claude Sonnet 5.5 | `anthropic/claude-sonnet-5.5` | yes | 2.00 / 10.00 | False | True | False | $3.48 to $10.21 |
# 
# Total for the models with run = True: about $0.59 to $1.68 (841 prompts each).
