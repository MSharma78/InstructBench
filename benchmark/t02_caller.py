# T02
# sends 1 prompt to 1 model on openrouter and returns 1 record to save
# reused from bench/generate.py (part 3)

import os
import time

from dotenv import load_dotenv
from openai import OpenAI

from t01_config import MAX_TOKENS, REASONING, TEMPERATURE

# loads the api key from .env
load_dotenv()

# one client for all models, pointed at openrouter
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.getenv("OPENROUTER_API_KEY"))


def ask(model_id, prompt, max_tokens=MAX_TOKENS, reasoning=REASONING, temperature=TEMPERATURE):
    """Sends 1 prompt to 1 model. Returns the answer, its label and its cost."""
    record = {"model": model_id}

    # usage = ask openrouter to send the cost
    extra = {"usage": {"include": True}}
    # reasoning = thinking setting. default is thinking off. None = the model's own default
    if reasoning is not None:
        extra["reasoning"] = reasoning
    # temperature None = not sent, so the model's own default is used (the GPT models reject 0, T24)
    temp = {} if temperature is None else {"temperature": temperature}

    # try up to 8 times (openrouter sometimes says "too many requests")
    for attempt in range(8):
        try:
            reply = client.chat.completions.create(
                model=model_id,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                extra_body=extra,
                **temp,
            )
            break
        except Exception as error:
            last_error = str(error)
            # wait 2, 4, 8, 16, 32, 60, 60, 60 seconds
            time.sleep(min(60, 2 ** (attempt + 1)))
    else:
        # 8 failures: save the error, so the prompt is not skipped silently
        record.update(response=None, label="api_error", error=last_error)
        return record

    choice = reply.choices[0]
    usage = reply.usage
    text = choice.message.content

    record["response"] = text
    # stop = finished, length = cut off at the token limit
    record["finish_reason"] = choice.finish_reason
    # the company that served the answer
    record["provider"] = getattr(reply, "provider", None)
    # tokens we sent, tokens the model wrote, and how many of those were thinking
    record["prompt_tokens"] = usage.prompt_tokens
    record["answer_tokens"] = usage.completion_tokens
    details = usage.completion_tokens_details
    record["thinking_tokens"] = (details.reasoning_tokens or 0) if details else 0
    record["cost"] = getattr(usage, "cost", 0)

    # label: what kind of answer is it?
    if not text or not text.strip():
        record["label"] = "empty"
    elif choice.finish_reason == "length":
        record["label"] = "cut_off"
    else:
        record["label"] = "ok"
    return record


# test: python t02_caller.py
if __name__ == "__main__":
    print(ask("qwen/qwen3.5-9b", "Name 3 colours. Answer in one line."))
