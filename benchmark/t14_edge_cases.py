# T14
# edge cases: runs every checker on unusual answers
# checks 2 things: no checker crashes, and every result is True or False
# saves the results in results/t14_edge_cases.md
# run: python t14_edge_cases.py

import json

import t11_way1 as way1
import t12_way2 as way2
from t01_config import RESULTS_DIR
from t10_paragraphs import split

# part 1 - the unusual answers

# the model sends nothing. None = no text at all, "" = empty text
none_answer = None
empty = ""

# the answer stops in the middle of P6 (the token limit was reached)
cut_off = (
    "P1: Bees live in large groups called colonies.\n"
    "P2: Worker bees fly from flower to flower.\n"
    "P3: They drink nectar and carry it home.\n"
    "P4: In the hive, they pass the nectar to other bees.\n"
    "P5: The bees spread it in small wax cells.\n"
    "P6: Then they fan the cells with their wi"
)

# headings, bold marks, bold words, and bullets with * instead of -
markdown = (
    "# How Bees Make Honey\n\n"
    "## P1: **Bees** live in hives.\n\n"
    "**P2:** They collect *nectar* from flowers.\n"
    "* first they find a flower\n"
    "* then they drink\n\n"
    "### P3: THE HIVE IS WARM.\n"
)

ANSWERS = {"none": none_answer, "empty": empty, "cut_off": cut_off, "markdown": markdown}

# the 2 real answers from T07 (less tidy than ours)
with open(RESULTS_DIR / "t07_early_check.jsonl", encoding="utf-8") as f:
    for i, line in enumerate(f, 1):
        ANSWERS[f"real_{i}"] = json.loads(line)["response"]

# part 2 - every checker, with simple example settings

WAY1 = {
    "word_use": (way1.word_use, ("river",)),
    "word_count": (way1.word_count, ("river", 2)),
    "word_ban": (way1.word_ban, ("river",)),
    "letter_count": (way1.letter_count, ("z", 5)),
}

WAY2 = {
    "sentences": (way2.sentences, ("at least", 2)),
    "words": (way2.words, ("at least", 40)),
    "first_word": (way2.first_word, ("however",)),
    "placeholders": (way2.placeholders, (1,)),
    "bullets": (way2.bullets, (2,)),
    "highlights": (way2.highlights, (1,)),
    "end_phrase": (way2.end_phrase, ("this is how it works",)),
    "quotes": (way2.quotes, ()),
    "capital_words": (way2.capital_words, (2,)),
    "all_capitals": (way2.all_capitals, ()),
    "all_lowercase": (way2.all_lowercase, ()),
    "no_commas": (way2.no_commas, ()),
    "no_double_letters": (way2.no_double_letters, ()),
    "first_person": (way2.first_person, ()),
    "second_person": (way2.second_person, ()),
    "number_format": (way2.number_format, (2,)),
}


def run(checker, text, args):
    # runs 1 checker. returns "pass", "fail", "CRASH: ..." or "NOT TRUE/FALSE: ..."
    try:
        result = checker(text, *args)
    except Exception as error:
        return f"CRASH: {error}"
    if result is True:
        return "pass"
    if result is False:
        return "fail"
    return f"NOT TRUE/FALSE: {result!r}"


# part 3 - run everything and write the results

lines = ["# T14: Edge cases", "", "Made by `python t14_edge_cases.py`.", ""]
problems = []

# how the splitter sees each answer
lines += ["## Splitter", "", "| Answer | Paragraphs found | Missing |", "|---|---|---|"]
for name, answer in ANSWERS.items():
    try:
        paras, missing = split(answer)
        lines.append(f"| {name} | {sorted(paras)} | {missing} |")
    except Exception as error:
        lines.append(f"| {name} | CRASH: {error} | |")
        problems.append(f"split on {name}: {error}")

# way 1: each checker on the whole answer
lines += ["", "## Way 1 (whole answer)", "", "| Checker | " + " | ".join(ANSWERS) + " |",
          "|---|" + "---|" * len(ANSWERS)]
for cname, (checker, args) in WAY1.items():
    cells = []
    for name, answer in ANSWERS.items():
        r = run(checker, answer, args)
        cells.append(r)
        if r not in ("pass", "fail"):
            problems.append(f"{cname} on {name}: {r}")
    lines.append(f"| {cname} | " + " | ".join(cells) + " |")

# way 2: each checker on every paragraph the splitter found, plus an empty paragraph ""
lines += ["", "## Way 2 (each paragraph)", "",
          "Each cell: how many paragraphs passed and failed. The column `empty paragraph` is 1 paragraph of \"\".", "",
          "| Checker | empty paragraph | " + " | ".join(n for n in ANSWERS if n not in ("none", "empty")) + " |",
          "|---|---|" + "---|" * (len(ANSWERS) - 2)]
free_passes = []
for cname, (checker, args) in WAY2.items():
    r = run(checker, "", args)
    if r == "pass":
        free_passes.append(cname)
    if r not in ("pass", "fail"):
        problems.append(f"{cname} on an empty paragraph: {r}")
    cells = [r]
    for name, answer in ANSWERS.items():
        if name in ("none", "empty"):
            continue
        paras, _ = split(answer)
        results = [run(checker, text, args) for text in paras.values()]
        bad = [x for x in results if x not in ("pass", "fail")]
        problems += [f"{cname} on {name}: {x}" for x in bad]
        cells.append(f"{results.count('pass')} pass / {results.count('fail')} fail" + (f" / {len(bad)} PROBLEM" if bad else ""))
    lines.append(f"| {cname} | " + " | ".join(cells) + " |")

# way 1 checkers that pass on an empty answer
free_passes_way1 = [cname for cname, (checker, args) in WAY1.items() if run(checker, "", args) == "pass"]

lines += ["", "## Free passes", "",
          "These checkers pass on an empty text. So the scorer must fail every rule of an empty answer, and every Way 2 rule of a missing paragraph.", "",
          f"- Way 1: {', '.join(free_passes_way1) or 'none'}",
          f"- Way 2: {', '.join(free_passes) or 'none'}",
          "", "## Problems", ""]
lines += [f"- {p}" for p in problems] or ["None. No checker crashed, and every result was True or False."]

with open(RESULTS_DIR / "t14_edge_cases.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(f"saved results/t14_edge_cases.md. problems: {len(problems)}")
