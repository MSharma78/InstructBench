# Task 008
# 5 Parts = 1. Setup: connect to OpenRouter, and load the prompts (our 300 plus Google's 541).
# 2. Token limit: how long each answer may be. It grows with k.
# 3. One call: send 1 prompt to 1 model, then save the answer with its label (ok, empty, cut off, error) and its cost.
# 4. Resume and cost: skip prompts that are already answered, and add up what we spent.
# 5. Main loop: every model × every prompt. Stop at $20.

# Part 1
# sends every prompt to every model (run: True in config.py) and saves the answers.
# Resumes after a crash. Stops when the cost reaches max_cost

import json
import os
import random
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from config import IFEVAL_DIR, MAX_COST, MODELS, RESPONSES_DIR

# Loads api key from .env
load_dotenv()

# one client for all models pointed at openrouter
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.getenv("OPENROUTER_API_KEY"))

def load_prompts():
    # our 300 new prompts + google's 541 real ifeval prompts, each marked with where it came from
    prompts = []
    files = [
        ("pilot", "datasets/pilot.jsonl"),
        ("ifeval", IFEVAL_DIR / "instruction_following_eval" / "data" / "input_data.jsonl"),
    ]
    for source, file in files:
        with open(file, encoding="utf-8") as f:
            for line in f:
                p = json.loads(line)
                p["source"] = source
                # k = number of instructions (google's prompts do not have it, so count them)
                p["k"] = len(p["instruction_id_list"])
                prompts.append(p)
    return prompts

# Part 2
def token_limit(p):
    # how many tokens the answer may use: the same 4096 for every prompt and every model
    # fixed, not growing with k: then the limit can never be the reason a score changes with k.
    # (the first gemma 3 4b run used 1024 + 256 per instruction. 15 of 841 answers were cut off,
    #  mostly google's k=1 prompts that ask for long documents. those 15 were asked again with 4096.)
    # costs almost nothing extra: we pay only for the tokens a model writes, not for the limit
    return 4096

# Part 3
def ask(model, p):
    # sends 1 prompt to 1 model. returns 1 record to save: the answer, its label and its cost.
    record = {"source": p["source"], "key": p["key"], "k": p["k"], "prompt": p["prompt"]}
    # try up to 8 times (openrouter sometimes says "too many requests" or has a short error)
    # 8 tries, not 5: in the test run (TASK-011) a busy provider needed minutes, not seconds
    for attempt in range(8):
        try:
            reply = client.chat.completions.create(
                model=model["id"],
                messages=[{"role": "user", "content": p["prompt"]}],
                temperature=0,
                max_tokens=token_limit(p),
                # ask openrouter to send the cost of this call
                extra_body={"usage": {"include": True}},
            )
            break
        except Exception as error:
            last_error = str(error)
            # wait 2, 4, 8, 16, 32, 60, 60, 60 seconds before the next try (about 4 minutes in total)
            time.sleep(min(60, 2 ** (attempt + 1)))
    else:
         # 8 failures: save the error, so the prompt is not skipped silently (the stage 1 bug)
        record.update(response=None, finish_reason=None, tokens=0, cost=0, label="api_error", error=last_error)
        return record

    # the answer
    choice = reply.choices[0]
    text = choice.message.content
    record["response"] = text
    record["finish_reason"] = choice.finish_reason
    record["tokens"] = reply.usage.completion_tokens if reply.usage else 0
    record["cost"] = getattr(reply.usage, "cost", 0) or 0

    # the label: what kind of answer is it?
    if not text or not text.strip():
        record["label"] = "empty"
    elif choice.finish_reason == "length":
        record["label"] = "cut_off"
    else:
        record["label"] = "ok"
    return record

# Part 4
def response_file(model):
    # one answer file per model, for example responses/llama_3.3_70b.jsonl
    return Path(RESPONSES_DIR) / (model["name"].replace(" ", "_").lower() + ".jsonl")


def load_done(model):
    # the prompts this model already answered, and what they cost so far
    done = set()
    cost = 0
    file = response_file(model)
    if file.exists():
        with open(file, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                cost += r["cost"]
                # api errors do not count as done: the next run tries them again
                if r["label"] != "api_error":
                    done.add((r["source"], r["key"]))
    return done, cost


# Part 5
def main():
    # 1 model per run, and an optional batch size:
    #   python generate.py "Gemma 3 4B" 100   -> the next 100 prompts of Gemma 3 4B
    #   python generate.py "Gemma 3 4B"       -> all prompts of Gemma 3 4B that are not done yet
    if len(sys.argv) < 2:
        print('Usage: python generate.py "<model name>" [batch size]')
        return
    name = sys.argv[1]
    batch = int(sys.argv[2]) if len(sys.argv) > 2 else None
    model = next((m for m in MODELS if m["name"] == name), None)
    if model is None:
        print(f"Unknown model: {name}. Names in config.py: {[m['name'] for m in MODELS]}")
        return
    # the switched-off models (run: False) never run, even by name
    if not model["run"]:
        print(f"{name} has run: False in config.py. Switch it on first.")
        return

    prompts = load_prompts()
    # mixed order with a fixed seed: the first 100 already include every k and some ifeval prompts
    # (in file order, the first 100 would be only our k=1 and k=2 prompts)
    random.Random(0).shuffle(prompts)
    Path(RESPONSES_DIR).mkdir(exist_ok=True)
    # what all models spent so far (read from all saved answer files), so $20 covers the whole study
    spent = sum(load_done(m)[1] for m in MODELS)

    done, _ = load_done(model)
    todo = [p for p in prompts if (p["source"], p["key"]) not in done]
    # this run does only the next batch
    if batch:
        todo = todo[:batch]
    print(f"{name}: {len(done)} done, {len(todo)} in this run, ${spent:.4f} spent so far")
    empties = 0

    # "a" adds to the end of the file, so old answers stay
    with open(response_file(model), "a", encoding="utf-8") as f:
        for p in todo:
            # stop at the cost limit
            if spent >= MAX_COST:
                print(f"Stopped: spent ${spent:.2f}, the limit is ${MAX_COST}")
                return
            record = ask(model, p)
            f.write(json.dumps(record) + "\n")
            # save to disk now, so a crash loses nothing
            f.flush()
            spent += record["cost"]
            # stop after 10 empty answers (the qwen problem)
            if record["label"] == "empty":
                empties += 1
                if empties >= 10:
                    print(f"{name}: 10 empty answers, stopped. Check it.")
                    return

    print(f"Done: {name}, {len(todo)} prompts. Spent ${spent:.4f} in total so far.")


# runs main() only when i start this file, not when another file imports it
if __name__ == "__main__":
    main()
