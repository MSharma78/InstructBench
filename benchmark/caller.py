# T02
# Sends 1 prompt to 1 model on OpenRouter and returns 1 record to save.
# Reused from bench/generate.py (part 3), plus the provider name and the token counts.

import os
import time

from dotenv import load_dotenv
from openai import OpenAI

from config import MAX_TOKENS, TEMPERATURE

# loads the api key from the .env file in E:\Instruct-Bench
load_dotenv()

# one client for all models, pointed at openrouter
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.getenv("OPENROUTER_API_KEY"))


def ask(model_id, prompt, max_tokens=MAX_TOKENS):
    """Sends 1 prompt to 1 model. Returns the answer, its label and what it cost."""
    record = {"model": model_id}

    # try up to 8 times (openrouter sometimes says "too many requests" or has a short error)
    for attempt in range(8):
        try:
            reply = client.chat.completions.create(
                model=model_id,
                messages=[{"role": "user", "content": prompt}],
                temperature=TEMPERATURE,
                max_tokens=max_tokens,
                # ask openrouter to send the cost of this call
                extra_body={"usage": {"include": True}},
            )
            break
        except Exception as error:
            last_error = str(error)
            # wait 2, 4, 8, 16, 32, 60, 60, 60 seconds before the next try
            time.sleep(min(60, 2 ** (attempt + 1)))
    else:
        # 8 failures: save the error, so the prompt is not skipped silently
        record.update(response=None, label="api_error", error=last_error)
        return record

    choice = reply.choices[0]
    text = choice.message.content
    usage = reply.usage

    record["response"] = text
    # "stop" = the model finished, "length" = cut off at the token limit
    record["finish_reason"] = choice.finish_reason
    # which company served the answer. openrouter adds this field, so the sdk keeps it as an extra
    record["provider"] = getattr(reply, "provider", None)
    # tokens: prompt = what we sent, answer = what the model wrote, thinking = hidden notes (part of answer)
    record["prompt_tokens"] = usage.prompt_tokens if usage else 0
    record["answer_tokens"] = usage.completion_tokens if usage else 0
    details = getattr(usage, "completion_tokens_details", None)
    record["thinking_tokens"] = (getattr(details, "reasoning_tokens", 0) or 0) if details else 0
    record["cost"] = (getattr(usage, "cost", 0) or 0) if usage else 0

    # the label: what kind of answer is it?
    if not text or not text.strip():
        record["label"] = "empty"
    elif choice.finish_reason == "length":
        record["label"] = "cut_off"
    else:
        record["label"] = "ok"
    return record


# test: python caller.py -> sends 1 short prompt to the smallest model
if __name__ == "__main__":
    import json
    print(json.dumps(ask("qwen/qwen3.5-9b", "Name 3 colours. Answer in one line."), indent=2))
