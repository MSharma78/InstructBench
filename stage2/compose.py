# Task 005
# Part 1
# Builds one prompt: a topic plus k instructions that do not clash
# Build one prompt and build_dataset calls it 300 times for 300 prompts.

import random
import re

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
    # check the settings once, after all instructions are made
    if not ok(names, settings):
        return build(k, key)  # impossible settings: build a new prompt
    return {
        "key": key,
        "k": k,
        "prompt": topic + " " + " ".join(texts),
        "instruction_id_list": names,
        "kwargs": settings,
    }

# Part 3
# checks that the settings of a prompt can all be true at once.
# the clash list (conflict.py) only checks instruction types. this checks their settings (numbers, words, letters).


def fixed_text(s):
    # text that every answer must contain, no matter how it is written
    # s: instruction type -> its settings
    # keywords that must appear
    parts = list(s.get("keywords:existence", {}).get("keywords", []))
    # "the word king at least 3 times" -> king king king
    kf = s.get("keywords:frequency")
    if kf and kf["relation"] == "at least":
        parts += [kf["keyword"]] * kf["frequency"]
    # the end phrase, for example "Is there anything else I can help with?"
    if "startend:end_checker" in s:
        parts.append(s["startend:end_checker"]["end_phrase"])
    # the word a paragraph must start with
    if "length_constraints:nth_paragraph_first_word" in s:
        parts.append(s["length_constraints:nth_paragraph_first_word"]["first_word"])
    # the section labels, for example SECTION SECTION SECTION for 3 sections
    if "detectable_format:multiple_sections" in s:
        ms = s["detectable_format:multiple_sections"]
        parts += [ms["section_spliter"]] * ms["num_sections"]
    # the P.S. marker
    if "detectable_content:postscript" in s:
        parts.append(s["detectable_content:postscript"]["postscript_marker"])
    # all of it as one text
    return " ".join(parts)


def ok(names, settings):
    # False if the settings cannot all be true. build() then throws the prompt away and makes a new one.
    # names: the instruction types | settings: their settings, in the same order
    # s: instruction type -> its settings
    s = dict(zip(names, settings))
    required = set()
    forbidden = set()
    # collect the words that must appear and the words that must not appear
    for v in settings:
        required.update(v.get("keywords", []))
        if "keyword" in v:
            required.add(v["keyword"])
        forbidden.update(v.get("forbidden_words", []))
        # google's code can ask for paragraph 5 out of 4
        if v.get("nth_paragraph", 0) > v.get("num_paragraphs", 99):
            return False
    # the same word cannot be required and forbidden
    if required & forbidden:
        return False

    # 5 more rules, found by the TASK-007 test (test_prompts.py)
    fixed = fixed_text(s)
    sections = s.get("detectable_format:multiple_sections", {})
    # 1. an ALL CAPS answer cannot have sections named "Section" (small letters)
    if "change_case:english_capital" in s and sections.get("section_spliter") == "Section":
        return False
    # 2. "letter e less than 3 times", but the fixed text already has 3 or more e's
    lf = s.get("keywords:letter_frequency")
    if lf and lf["let_relation"] == "less than" and fixed.lower().count(lf["letter"]) >= lf["let_frequency"]:
        return False
    # 3. "less than 2 ALL-CAPS words", but the word SECTION must appear 2 or more times
    cw = s.get("change_case:capital_word_frequency")
    if cw and cw["capital_relation"] == "less than" and sections.get("section_spliter") == "SECTION":
        if sections["num_sections"] >= cw["capital_frequency"]:
            return False
    # 4. a forbidden word is in the fixed text, for example "help" when the end phrase has "help"
    # re.findall cuts the fixed text into single words
    if forbidden & set(re.findall(r"\w+", fixed.lower())):
        return False
    # 5. "less than 1 sentence" is impossible: any answer has at least 1 sentence
    ns = s.get("length_constraints:number_sentences")
    if ns and ns["relation"] == "less than" and ns["num_sentences"] <= 1:
        return False
    # nothing found: the prompt is possible
    return True
