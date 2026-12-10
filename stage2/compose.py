# Part 1
# Builds one prompt: a topic plus k instructions that do not clash

import random

from conflict import clashes
from registry import SOLO_ONLY, STACKABLE, make
from topics import TOPICS


def pick(k):
    """Picks k instruction types that do not clash. Tries again until it finds k."""
    # solo-only types are allowed only at k=1
    names = STACKABLE + SOLO_ONLY if k == 1 else STACKABLE
    while True:
        order = random.sample(names, len(names))  # a shuffled copy
        picked = []
        for name in order:
            if not any(clashes(name, p) for p in picked):
                picked.append(name)
            if len(picked) == k:
                return picked

# Part 2

def build(k, key):
    """Builds one prompt in IFEval's format: a topic plus k instructions."""
    topic = random.choice(TOPICS)
    names = pick(k)
    texts = []
    settings = []
    for name in names:
        # repeat_prompt needs to know the request it must repeat
        extra = {"prompt_to_repeat": topic} if name == "combination:repeat_prompt" else {}
        text, args = make(name, **extra)
        texts.append(text)
        settings.append(args or {})
        if not ok(settings):
            return build(k, key)  # impossible settings: build a new prompt
    return {
        "key": key,
        "k": k,
        "prompt": topic + " " + " ".join(texts),
        "instruction_id_list": names,
        "kwargs": settings,
    }

# Part 3

def ok(settings):
    """False if the settings cannot all be true."""
    required = set()
    forbidden = set()
    for s in settings:
        required.update(s.get("keywords", []))
        if "keyword" in s:
            required.add(s["keyword"])
        forbidden.update(s.get("forbidden_words", []))
        # google's code can ask for paragraph 5 out of 4
        if s.get("nth_paragraph", 0) > s.get("num_paragraphs", 99):
            return False
    # the same word cannot be required and forbidden
    return not (required & forbidden)


   

