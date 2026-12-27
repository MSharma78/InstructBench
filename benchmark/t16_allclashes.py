# T16
# settings check: ok() throws away a prompt whose words or numbers cannot all be true
# type clashes (for example all capitals + all lowercase) are in t15_clash.py
#
# 1 rule = 1 dictionary, for example:
#   {"type": "word_use", "word": "river"}                          way 1, whole essay
#   {"type": "words", "p": 3, "relation": "at least", "n": 80}     way 2, paragraph P3
#
# the 6 checks:
#   1. same word used and banned          "use river" + "do not use river"
#   2. banned word in the topic           "do not use honey" in the essay about honey
#   3. letter limit broken by fixed words "z fewer than 5 times" + "use zebra 4 times"
#   4. banned word in a fixed phrase      "do not use point" + "ends with ...the key point"
#   5. pronoun in a fixed phrase          "now we know why" in a second person paragraph
#   6. sentence and word numbers          for example 300 words in fewer than 5 sentences

import re

# words that first person and second person forbid (same lists as t12_way2.py)
NOT_IN_FIRST = {"you"}
NOT_IN_SECOND = {"i", "me", "my", "we", "us", "our"}


def words_in(text):
    # the words of a text, in lowercase
    return set(re.findall(r"[a-z']+", text.lower()))


def ok(topic, rules):
    """True if all rules can be true at once. False and the reason if not."""
    # the words a rule makes the model write, and the words it bans
    used = [r["word"] for r in rules if r["type"] in ("word_use", "word_count")]
    banned = {r["word"] for r in rules if r["type"] == "word_ban"}
    # fixed text the model must write: first words and end phrases
    fixed = [r["word"] for r in rules if r["type"] == "first_word"] + [r["phrase"] for r in rules if r["type"] == "end_phrase"]

    # 1. same word used and banned
    if banned & set(used):
        return False, f"used and banned: {banned & set(used)}"

    # 2. banned word in the topic
    if banned & words_in(topic):
        return False, f"banned word in the topic: {banned & words_in(topic)}"

    # 3. letter limit broken by fixed words
    # all text the model must write: each used word as many times as asked, plus first words and end phrases
    must_write = " ".join(r["word"] for r in rules if r["type"] == "word_use")
    must_write += " " + " ".join((r["word"] + " ") * r["n"] for r in rules if r["type"] == "word_count")
    must_write += " " + " ".join(fixed)
    for r in rules:
        if r["type"] == "letter_count" and must_write.count(r["letter"]) >= r["n"]:
            return False, f'letter "{r["letter"]}" is already {must_write.count(r["letter"])} times in the required words'

    # 4. banned word in a fixed phrase
    in_fixed = banned & words_in(" ".join(fixed))
    if in_fixed:
        return False, f"banned word in a first word or end phrase: {in_fixed}"

    # rules of each paragraph, for checks 5 and 6
    by_par = {}
    for r in rules:
        if "p" in r:
            by_par.setdefault(r["p"], {})[r["type"]] = r

    for p, par in by_par.items():
        # 5. pronoun in a fixed phrase: the first word or end phrase breaks the person rule
        first = par.get("first_word", {}).get("word", "")
        end = par.get("end_phrase", {}).get("phrase", "")
        par_fixed = words_in(first + " " + end)
        if "first_person" in par and par_fixed & NOT_IN_FIRST:
            return False, f"P{p}: first person, but the fixed text has {par_fixed & NOT_IN_FIRST}"
        if "second_person" in par and par_fixed & NOT_IN_SECOND:
            return False, f"P{p}: second person, but the fixed text has {par_fixed & NOT_IN_SECOND}"

        # 6. sentence and word numbers: a sentence must have between 3 and 40 words
        if "sentences" in par and "words" in par:
            s, w = par["sentences"], par["words"]
            # at least w words in fewer than s sentences: at most s - 1 sentences
            if w["relation"] == "at least" and s["relation"] == "fewer than" and w["n"] / (s["n"] - 1) > 40:
                return False, f"P{p}: {w['n']} words in fewer than {s['n']} sentences"
            # at least s sentences in fewer than w words: at most w - 1 words
            if s["relation"] == "at least" and w["relation"] == "fewer than" and (w["n"] - 1) / s["n"] < 3:
                return False, f"P{p}: {s['n']} sentences in fewer than {w['n']} words"

    return True, ""


# tests. they run only with: python t16_allclashes.py
if __name__ == "__main__":
    topic = "how bees make honey"

    def check(name, rules, expected):
        # runs ok() and checks the answer. prints the reason for the fail tests
        result, reason = ok(topic, rules)
        assert result is expected, (name, reason)
        print(f"{name} passed" + (f" ({reason})" if reason else ""))

    # 1. same word used and banned
    check("1 pass", [{"type": "word_use", "word": "river"}, {"type": "word_ban", "word": "lamp"}], True)
    check("1 fail", [{"type": "word_use", "word": "river"}, {"type": "word_ban", "word": "river"}], False)

    # 2. banned word in the topic
    check("2 pass", [{"type": "word_ban", "word": "lamp"}], True)
    check("2 fail", [{"type": "word_ban", "word": "honey"}], False)

    # 3. letter limit broken by fixed words. "zebra" 4 times has 4 z
    check("3 pass", [{"type": "word_count", "word": "zebra", "n": 4}, {"type": "letter_count", "letter": "z", "n": 5}], True)
    check("3 fail", [{"type": "word_count", "word": "zebra", "n": 4}, {"type": "letter_count", "letter": "z", "n": 4}], False)

    # 4. banned word in a fixed phrase
    check("4 pass", [{"type": "word_ban", "word": "lamp"}, {"type": "end_phrase", "p": 8, "phrase": "and that is the key point"}], True)
    check("4 fail", [{"type": "word_ban", "word": "point"}, {"type": "end_phrase", "p": 8, "phrase": "and that is the key point"}], False)

    # 5. pronoun in a fixed phrase. "now we know why" has "we"
    check("5 pass", [{"type": "second_person", "p": 4}, {"type": "end_phrase", "p": 4, "phrase": "this is how it works"}], True)
    check("5 fail", [{"type": "second_person", "p": 4}, {"type": "end_phrase", "p": 4, "phrase": "now we know why"}], False)

    # 6. sentence and word numbers. 100 words in 4 sentences = 25 per sentence (ok). 300 in 4 = 75 (not ok)
    check("6 pass", [{"type": "words", "p": 2, "relation": "at least", "n": 100},
                     {"type": "sentences", "p": 2, "relation": "fewer than", "n": 5}], True)
    check("6 fail", [{"type": "words", "p": 2, "relation": "at least", "n": 300},
                     {"type": "sentences", "p": 2, "relation": "fewer than", "n": 5}], False)

    print("all 12 tests passed")

# result of the last run:
# 1 pass passed
# 1 fail passed (used and banned: {'river'})
# 2 pass passed
# 2 fail passed (banned word in the topic: {'honey'})
# 3 pass passed
# 3 fail passed (letter "z" is already 4 times in the required words)
# 4 pass passed
# 4 fail passed (banned word in a first word or end phrase: {'point'})
# 5 pass passed
# 5 fail passed (P4: second person, but the fixed text has {'we'})
# 6 pass passed
# 6 fail passed (P2: 300 words in fewer than 5 sentences)
# all 12 tests passed
