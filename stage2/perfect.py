# Task 007
# Writes a perfect fake answer for a prompt, from the rules only (no model).
# The answer does not need to make sense. It only needs to pass google's checker.
# If no fake answer can pass, the prompt is impossible (test_prompts.py uses this).

import itertools
from langs import LANG_TEXT

# english filler words (no commas). the fake answer is made of these words.
ENGLISH = "the weather is nice today and we walk in the park with our good old friends at noon".split()


def write_answer(s, sentences, words_each, dot):
    # s: instruction type -> its settings, for example {"punctuation:no_comma": {}, ...}
    # sentences: how many filler sentences to write
    # words_each: how many words in each sentence
    # dot: True = end each sentence with "." | False = no full stops at all
    # returns one answer text, or None if this size cannot work

    # Part 1
    # solo-only types (only at k=1). each one has 1 fixed answer that always passes.
    if "detectable_format:constrained_response" in s:
        return "My answer is yes."
    if "detectable_format:json_format" in s:
        return '{"answer": "yes"}'
    if "combination:two_responses" in s:
        return "the first answer.\n******\nthe second answer."
    if "combination:repeat_prompt" in s:
        # repeat the request word for word, then answer
        return s["combination:repeat_prompt"]["prompt_to_repeat"] + " here is my answer."

    # Part 2
    # filler words: right language, no banned letter, no banned word
    # language: "en" unless the prompt says "your entire response should be in <language>"
    language = s.get("language:response_language", {}).get("language", "en")
    pool = ENGLISH if language == "en" else LANG_TEXT[language].split()
    # banned words: the forbidden words of the prompt
    banned_letters = set()
    banned_words = set(s.get("keywords:forbidden_words", {}).get("forbidden_words", []))
    # "letter e less than 3 times" -> filler words must not have an e
    lf = s.get("keywords:letter_frequency")
    if lf and lf["let_relation"] == "less than":
        banned_letters.add(lf["letter"])
    # "the word king less than 2 times" -> filler words must not have king
    kf = s.get("keywords:frequency")
    if kf and kf["relation"] == "less than":
        banned_words.add(kf["keyword"])
    # keep only the filler words with no banned letter and no banned word
    pool = [w for w in pool if not set(w.lower()) & banned_letters and not any(b in w.lower() for b in banned_words)]
    # if no word is left, use "1" (it has no letters)
    pool = pool or ["1"]

    # Part 3
    # sentences made of filler words
    end = "." if dot else ""
    # cycle hands out the filler words in a loop: the, weather, is, ... then the again
    cycle = itertools.cycle(pool)
    # lines = a list of sentences, each with words_each words
    lines = [" ".join(next(cycle) for _ in range(words_each)) + end for _ in range(sentences)]

    # extras that some instructions need. they all go into the first sentence.
    # keywords that must appear ([:] makes a copy, so the prompt's own list stays the same)
    extras = s.get("keywords:existence", {}).get("keywords", [])[:]
    # "the word king at least 3 times" -> add king 3 times
    if kf and kf["relation"] == "at least":
        extras += [kf["keyword"]] * kf["frequency"]
    # placeholders like [1], as many as asked
    extras += ["[1]"] * s.get("detectable_content:number_placeholders", {}).get("num_placeholders", 0)
    # highlighted sections like *1*, as many as asked
    extras += ["*1*"] * s.get("detectable_format:number_highlighted_sections", {}).get("num_highlights", 0)
    # "at least 5 ALL-CAPS words" -> add QQ 5 times (uses a letter that is not banned)
    cw = s.get("change_case:capital_word_frequency")
    if cw and cw["capital_relation"] == "at least":
        cap = next(c for c in "QZXJKVWYBGM" if c.lower() not in banned_letters)
        extras += [cap * 2] * cw["capital_frequency"]
    # "letter e at least 4 times" -> add eeee
    if lf and lf["let_relation"] == "at least":
        extras.append(lf["letter"] * lf["let_frequency"])
    # a title in double angular brackets
    if "detectable_format:title" in s:
        extras.append("<<1>>")
    # add all extras to the end of the first sentence
    if extras:
        lines[0] += " " + " ".join(extras)

    # Part 4
    # paragraphs: how many does the prompt ask for? (1 if it does not say)
    nth = s.get("length_constraints:nth_paragraph_first_word")
    npar = s.get("length_constraints:number_paragraphs")
    count = nth["num_paragraphs"] if nth else npar["num_paragraphs"] if npar else 1
    # each paragraph needs at least 1 sentence, so this size cannot work
    if sentences < count:
        return None
    # deal the sentences out to the paragraphs like cards: 1st to paragraph 1, 2nd to paragraph 2, ...
    paragraphs = [" ".join(lines[i::count]) for i in range(count)]
    # "paragraph 3 must start with the word land" -> put land at the start of paragraph 3
    if nth:
        n = nth["nth_paragraph"] - 1
        paragraphs[n] = nth["first_word"] + " " + paragraphs[n]

    # sections, bullets and P.S. go in the last paragraph
    # sections: SECTION 1 ..., SECTION 2 ...
    ms = s.get("detectable_format:multiple_sections")
    if ms:
        for i in range(ms["num_sections"]):
            paragraphs[-1] += f" {ms['section_spliter']} {i + 1} {pool[0]}{end}"
    # bullets: each one on its own line, starting with "* "
    bl = s.get("detectable_format:number_bullet_lists")
    if bl:
        paragraphs[-1] += f"\n* {pool[0]}" * bl["num_bullets"]
    # P.S. on its own line at the end
    ps = s.get("detectable_content:postscript")
    if ps:
        # no space after the marker: "p.s. word" counts as 2 sentences
        paragraphs[-1] += f"\n{ps['postscript_marker'].lower()}{pool[0]}{end}"
    # join the paragraphs: *** if the prompt asks for *** dividers, else a blank line
    text = ("\n***\n" if npar else "\n\n").join(paragraphs)

    # Part 5
    # end phrase: added last. lowercase is fine, the checker ignores case.
    ec = s.get("startend:end_checker")
    if ec:
        text += " " + ec["end_phrase"].lower()
    # whole answer in capital letters
    if "change_case:english_capital" in s:
        text = text.upper()
    # whole answer in small letters
    if "change_case:english_lowercase" in s:
        text = text.lower()
    # wrap the whole answer in double quotes
    if "startend:quotation" in s:
        text = '"' + text + '"'
    return text
