# T17
# prompt builder: makes 1 prompt = topic + P1 to P10 frame + 100 shuffled, numbered rules
# 3 kinds:
#   way1   100 way 1 rules (60 use, 20 use n times, 16 do not use, 4 letters)
#   way2   100 way 2 rules, 10 for each paragraph
#   mixed  50 way 1 rules (30, 10, 8, 2) + 50 way 2 rules, 5 for each paragraph
# 1 rule = 1 dictionary (format from t16_allclashes.py), for example {"type": "words", "p": 3, "relation": "at least", "n": 80}
# a prompt that fails ok() (t16) is thrown away and made again

from t05_words import WORDS
from t06_wording import FRAME, WAY1, WAY2
from t08_ranges import (END_PHRASES, FIRST_WORDS, LETTERS, MIX_MIXED, MIX_WAY1_ONLY,
                        RANGES_WAY1, RANGES_WAY2, RELATIONS)
from t15_clash import clashes
from t16_allclashes import ok

# the 15 way 2 types. "person" is 1 type: first_person here, and the builder may switch it to second_person
TYPES2 = [t for t in WAY2 if t != "second_person"]


def way1_rules(mix, rng):
    # way 1 rules for the whole essay. every word is different
    words = rng.sample(WORDS, mix["word_use"] + mix["word_count"] + mix["word_ban"])
    rules = []
    for _ in range(mix["word_use"]):
        rules.append({"type": "word_use", "word": words.pop()})
    for _ in range(mix["word_count"]):
        rules.append({"type": "word_count", "word": words.pop(), "n": rng.randint(*RANGES_WAY1["word_count"])})
    for _ in range(mix["word_ban"]):
        rules.append({"type": "word_ban", "word": words.pop()})
    # each letter at most once
    for letter in rng.sample(LETTERS, mix["letter_count"]):
        rules.append({"type": "letter_count", "letter": letter, "n": rng.randint(*RANGES_WAY1["letter_count"])})
    return rules


def way2_rule(name, p, rng):
    # 1 way 2 rule for paragraph p, with its values picked from t08_ranges.py
    rule = {"type": name, "p": p}
    if name == "first_person" and rng.random() < 0.5:
        rule["type"] = "second_person"
    if name in ("sentences", "words"):
        rule["relation"] = rng.choice(RELATIONS)
        key = name + ("_at_least" if rule["relation"] == "at least" else "_fewer_than")
        rule["n"] = rng.randint(*RANGES_WAY2[key])
    elif name in RANGES_WAY2:
        rule["n"] = rng.randint(*RANGES_WAY2[name])
    if name == "first_word":
        rule["word"] = rng.choice(FIRST_WORDS)
    if name == "end_phrase":
        rule["phrase"] = rng.choice(END_PHRASES)
    return rule


def way2_rules(per_par, rng):
    # per_par rules for each of P1 to P10. no 2 rules in one paragraph clash (t15)
    rules = []
    for p in range(1, 11):
        picked = []
        for name in rng.sample(TYPES2, len(TYPES2)):
            if not any(clashes(name, other) for other in picked):
                picked.append(name)
            if len(picked) == per_par:
                break
        rules += [way2_rule(name, p, rng) for name in picked]
    return rules


def text(rule):
    # the sentence for 1 rule, from t06_wording.py
    template = WAY1.get(rule["type"]) or WAY2[rule["type"]]
    return template.format(**rule)


def build(key, kind, topic, rng):
    """Makes 1 prompt of kind "way1", "way2" or "mixed". rng = random.Random(seed), so a rerun gives the same prompt."""
    while True:
        if kind == "way1":
            rules = way1_rules(MIX_WAY1_ONLY, rng)
        elif kind == "way2":
            rules = way2_rules(10, rng)
        else:
            rules = way1_rules(MIX_MIXED, rng) + way2_rules(5, rng)
        # t16: keep the prompt only if all rules can be true at once
        if ok(topic, rules)[0]:
            break

    # shuffle, then number 1 to 100. the saved order = the order in the prompt (for the position study)
    rng.shuffle(rules)
    lines = [f"{i}. {text(r)}" for i, r in enumerate(rules, 1)]
    prompt = FRAME.format(topic=topic) + "\n" + "\n".join(lines)
    return {"key": key, "kind": kind, "topic": topic, "prompt": prompt, "rules": rules}


# test: python t17_builder.py
# builds 1 prompt of each kind, checks the counts, and saves them in results/t17_sample_prompts.md to read
if __name__ == "__main__":
    import random
    from collections import Counter

    from t01_config import RESULTS_DIR
    from t04_topics import TOPICS

    rng = random.Random(0)
    out = ["# T17: 1 sample prompt of each kind", "", "Made by `python t17_builder.py`.", ""]

    for kind, topic in [("way1", TOPICS[0]), ("way2", TOPICS[1]), ("mixed", TOPICS[2])]:
        p = build(kind + "_sample", kind, topic, rng)
        rules = p["rules"]
        way1 = [r for r in rules if "p" not in r]
        per_par = Counter(r["p"] for r in rules if "p" in r)

        # the counts must match the design
        assert len(rules) == 100
        assert ok(topic, rules)[0]
        if kind == "way1":
            assert len(way1) == 100
        if kind == "way2":
            assert len(way1) == 0 and set(per_par.values()) == {10}
        if kind == "mixed":
            assert len(way1) == 50 and set(per_par.values()) == {5}

        print(f"{kind}: 100 rules, way 1 = {len(way1)}, way 2 per paragraph = {dict(sorted(per_par.items()))}")
        out += [f"## {kind}", "", "```", p["prompt"], "```", ""]

    with open(RESULTS_DIR / "t17_sample_prompts.md", "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("saved results/t17_sample_prompts.md")

# result of the last run:
# way1: 100 rules, way 1 = 100, way 2 per paragraph = {}
# way2: 100 rules, way 1 = 0, way 2 per paragraph = {1: 10, 2: 10, 3: 10, 4: 10, 5: 10, 6: 10, 7: 10, 8: 10, 9: 10, 10: 10}
# mixed: 100 rules, way 1 = 50, way 2 per paragraph = {1: 5, 2: 5, 3: 5, 4: 5, 5: 5, 6: 5, 7: 5, 8: 5, 9: 5, 10: 5}
# saved results/t17_sample_prompts.md
