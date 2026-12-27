# T18
# perfect-answer builder: code writes a correct essay for a prompt, in simple sentences
# then our checkers grade it. if even this essay fails a rule, the prompt is impossible
# the essays are never sent to a model. they only prove that each prompt can be passed
#
# how 1 paragraph is written:
#   1. an opening sentence. the first word (if any) comes first
#   2. the way 1 words, 3 in each part: "it is about the river and the lamp and the garden"
#   3. 1 part for each way 2 rule that needs text: capital words, placeholders, highlights, numbers, person
#   4. the end phrase last (in the last bullet point if there are bullets)
#   5. extra filler if the paragraph needs more words or sentences
#   6. quotes, all capitals or all lowercase are done last, on the whole paragraph

import re

import t11_way1 as way1
import t12_way2 as way2
from t05_words import WORDS, has_double
from t10_paragraphs import split

# part 1 - check 1 rule on 1 answer

# the values each checker needs, in order
ARGS = {
    "word_use": ["word"], "word_count": ["word", "n"], "word_ban": ["word"], "letter_count": ["letter", "n"],
    "sentences": ["relation", "n"], "words": ["relation", "n"], "first_word": ["word"], "placeholders": ["n"],
    "bullets": ["n"], "highlights": ["n"], "end_phrase": ["phrase"], "quotes": [], "capital_words": ["n"],
    "all_capitals": [], "all_lowercase": [], "no_commas": [], "no_double_letters": [],
    "first_person": [], "second_person": [], "number_format": ["n"],
}


def check_rule(rule, answer):
    """True if the answer follows the rule. an empty answer and a missing paragraph fail (T14)."""
    if not answer or not answer.strip():
        return False
    values = [rule[k] for k in ARGS[rule["type"]]]
    # way 1: the whole answer
    if "p" not in rule:
        return getattr(way1, rule["type"])(answer, *values)
    # way 2: only its paragraph
    paras, _ = split(answer)
    if rule["p"] not in paras:
        return False
    return getattr(way2, rule["type"])(paras[rule["p"]], *values)


# part 2 - the pieces of text the essay is made of

# none of these words: has double letters, has j q x or z, is in the way 1 word list, or is a pronoun
CAPS = ["VERY", "CLEAR", "AND", "TRUE", "NOW"]
PLACEHOLDERS = ["write to [name]", "at [place]", "on [day]"]
HIGHLIGHTS = ["*one part*", "*a second part*", "*a third part*"]
NUMBERS = ["two of them", "12 more", "four more", "40 at most"]
OPENING = "this part is about a few things"
FILLER = "this part is about a few more things"
BULLET = "a short point"

# a check on the pieces above, so the essay can never break a rule by accident
_pieces = " ".join(CAPS + PLACEHOLDERS + HIGHLIGHTS + NUMBERS + [OPENING, FILLER, BULLET, "it is about the", "find it here", "there are"])
for w in re.findall(r"[a-z]+", _pieces.lower()):
    assert not has_double(w) and not set(w) & set("jqxz") and w not in WORDS, w
    assert w not in ("i", "me", "my", "we", "us", "our", "you"), w


# part 3 - write 1 paragraph

def join(clauses, r, bullets, phrase):
    # puts the clauses into sentences, adds bullets, then quotes or case
    s = len(clauses)
    if "sentences" in r and r["sentences"]["relation"] == "fewer than":
        # bullet lines after the last full stop count as 1 more sentence
        s = min(s, r["sentences"]["n"] - 1 - (1 if bullets else 0))
    size = -(-len(clauses) // s)  # clauses in each sentence, rounded up
    sentences = []
    for i in range(0, len(clauses), size):
        group = clauses[i:i + size]
        # no "and and" before an end phrase that starts with "and"
        body = group[0] + "".join((" " if c.startswith("and ") else " and ") + c for c in group[1:])
        sentences.append(body[0].upper() + body[1:] + ".")
    text = " ".join(sentences)

    # bullets after the sentences. the end phrase goes into the last bullet point
    if bullets:
        lines = ["- " + BULLET] * bullets
        if phrase:
            lines[-1] = "- " + phrase
        text += "\n" + "\n".join(lines)

    if "quotes" in r:
        text = '"' + text + '"'
    if "all_capitals" in r:
        text = text.upper()
    if "all_lowercase" in r:
        text = text.lower()
    return text


def paragraph(r, words):
    # r = the way 2 rules of this paragraph ({type: rule}), words = the way 1 words for this paragraph
    first = r["first_word"]["word"] + " " if "first_word" in r else ""
    clauses = [first + OPENING]
    for i in range(0, len(words), 3):
        clauses.append("it is about " + " and ".join("the " + w for w in words[i:i + 3]))
    if "capital_words" in r:
        clauses.append("this is " + " ".join(CAPS[:r["capital_words"]["n"]]))
    if "placeholders" in r:
        clauses.append(" ".join(PLACEHOLDERS[:r["placeholders"]["n"]]))
    if "highlights" in r:
        clauses.append("this is " + " and ".join(HIGHLIGHTS[:r["highlights"]["n"]]))
    if "number_format" in r:
        clauses.append("there are " + " and ".join(NUMBERS[:r["number_format"]["n"]]))
    if "first_person" in r:
        clauses.append("we find it here")
    if "second_person" in r:
        clauses.append("you find it here")

    phrase = r["end_phrase"]["phrase"] if "end_phrase" in r else ""
    bullets = r["bullets"]["n"] if "bullets" in r else 0
    # the end phrase is the last clause, unless it goes into the last bullet point
    end = [phrase] if phrase and not bullets else []

    # more sentences or more words if a rule asks for them
    filler = []
    need_sentences = r["sentences"]["n"] if "sentences" in r and r["sentences"]["relation"] == "at least" else 0
    while len(clauses + filler + end) < need_sentences:
        filler.append(FILLER)
    text = join(clauses + filler + end, r, bullets, phrase)
    if "words" in r and r["words"]["relation"] == "at least":
        while not way2.words(text, "at least", r["words"]["n"]) and len(filler) < 50:
            filler.append(FILLER)
            text = join(clauses + filler + end, r, bullets, phrase)
    return text


# part 4 - write the whole essay

def perfect(prompt):
    """Writes a correct essay for a prompt from t17_builder.py."""
    rules = prompt["rules"]
    # every way 1 word, as many times as asked
    uses = []
    for r in rules:
        if r["type"] == "word_use":
            uses.append(r["word"])
        if r["type"] == "word_count":
            uses += [r["word"]] * r["n"]
    # share the words over the 10 paragraphs: 1st word to P1, 2nd to P2, ...
    words_for = {p: uses[p - 1::10] for p in range(1, 11)}
    # the way 2 rules of each paragraph
    by_par = {p: {} for p in range(1, 11)}
    for r in rules:
        if "p" in r:
            by_par[r["p"]][r["type"]] = r
    return "\n\n".join(f"P{p}: " + paragraph(by_par[p], words_for[p]) for p in range(1, 11))


# test: python t18_perfect.py
# builds 1,000 test prompts with t17_builder.py, writes a perfect essay for each, and checks every rule
# saves the summary, any failures and 3 sample essays in results/t18_perfect.md
if __name__ == "__main__":
    import random

    from t01_config import RESULTS_DIR
    from t04_topics import TOPICS
    from t17_builder import build, text

    rng = random.Random(1)
    kinds = ["way1", "way2", "mixed"]
    counts = {k: {"prompts": 0, "passed": 0} for k in kinds}
    failures = []
    samples = {}

    import json

    # record of all 1,000 test prompts: the prompt, its rules, the perfect essay and the failed rules
    record = open(RESULTS_DIR / "t18_test_prompts.jsonl", "w", encoding="utf-8")

    for i in range(1000):
        kind = kinds[i % 3]
        prompt = build(f"test_{i}", kind, TOPICS[i % 100], rng)
        essay = perfect(prompt)
        failed = [r for r in prompt["rules"] if not check_rule(r, essay)]
        counts[kind]["prompts"] += 1
        counts[kind]["passed"] += not failed
        failures += [(prompt["key"], r, essay) for r in failed]
        samples.setdefault(kind, (prompt, essay))
        record.write(json.dumps({**prompt, "essay": essay, "passed": not failed,
                                 "failed_rules": [text(r) for r in failed]}) + "\n")

    record.close()

    # the report
    out = ["# T18: Perfect-answer test", "", "Made by `python t18_perfect.py`.", "",
           "1,000 test prompts from `t17_builder.py`. Code wrote a perfect essay for each, and the checkers graded every rule.", "",
           "| Kind | Prompts | Perfect essay passed all 100 rules |", "|---|---|---|"]
    for k in kinds:
        out.append(f"| {k} | {counts[k]['prompts']} | {counts[k]['passed']} |")

    out += ["", "## Failed rules", ""]
    if not failures:
        out.append("None. Every prompt can be passed.")
    for key, r, essay in failures[:20]:
        par = split(essay)[0].get(r.get("p"), "(whole essay)")
        out += [f"- {key}: {text(r)}", f"  - paragraph: `{par[:200]}`"]
    if len(failures) > 20:
        out.append(f"- ... and {len(failures) - 20} more")

    for k in kinds:
        prompt, essay = samples[k]
        out += ["", f"## Sample: {k} (topic: {prompt['topic']})", "", "```", essay, "```", "",
                "| # | Rule | Pass |", "|---|---|---|"]
        out += [f"| {n} | {text(r)} | {'yes' if check_rule(r, essay) else '**NO**'} |" for n, r in enumerate(prompt["rules"], 1)]

    with open(RESULTS_DIR / "t18_perfect.md", "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    for k in kinds:
        print(f"{k}: {counts[k]['passed']} of {counts[k]['prompts']} prompts passed")
    print(f"failed rules: {len(failures)}. saved results/t18_perfect.md")

# result of the last run:
# way1: 334 of 334 prompts passed
# way2: 333 of 333 prompts passed
# mixed: 333 of 333 prompts passed
# failed rules: 0. saved results/t18_perfect.md
