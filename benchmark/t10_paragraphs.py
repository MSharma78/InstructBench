# T10
# paragraph splitter: cuts an answer into P1 to P10
# the way 2 checkers need it, because each way 2 rule checks only one paragraph

import re

# a mark at the start of a line: "P3:", "**P3:**", "## P3:" or "p3:" (all lowercase answers)
MARK = re.compile(r"^[*#\s]*P(\d+)[*\s]*:[*]*\s*", re.M | re.I)


def split(answer):
    """Cuts an answer into paragraphs. Returns {number: text} and the list of missing numbers."""
    paragraphs = {}
    marks = list(MARK.finditer(answer or ""))

    for i, mark in enumerate(marks):
        number = int(mark.group(1))
        # the paragraph runs from the end of its mark to the start of the next mark
        end = marks[i + 1].start() if i + 1 < len(marks) else len(answer)
        # if a number comes twice, keep the first one
        if number not in paragraphs:
            paragraphs[number] = answer[mark.end():end].strip()

    # P1 to P10 that the model did not write. their way 2 rules count as failed
    missing = [n for n in range(1, 11) if n not in paragraphs]
    return paragraphs, missing


# tests. they run only with: python t10_paragraphs.py
# (when another file imports split(), the tests do not run)
if __name__ == "__main__":

    def essay(numbers, mark="P{n}:"):
        # a fake essay: one short paragraph for each number, for example "P3: text of paragraph 3"
        return "\n".join(mark.format(n=n) + f" text of paragraph {n}" for n in numbers)

    # test 1: a correct essay. all 10 paragraphs, nothing missing
    paras, missing = split(essay(range(1, 11)))
    assert sorted(paras) == list(range(1, 11)) and missing == []
    assert paras[3] == "text of paragraph 3"
    print("test 1 passed: correct essay")

    # test 2: the model skips P7. P7 must be reported as missing
    paras, missing = split(essay([1, 2, 3, 4, 5, 6, 8, 9, 10]))
    assert missing == [7]
    print("test 2 passed: missing P7")

    # test 3: marks in bold, for example **P3:**. the stars must not end up in the paragraph text
    paras, missing = split(essay(range(1, 11), mark="**P{n}:**"))
    assert missing == [] and paras[3] == "text of paragraph 3"
    print("test 3 passed: bold marks")

    # test 4: extra text before P1. it must not go into P1
    paras, missing = split("Here is your essay:\n" + essay(range(1, 11)))
    assert missing == [] and paras[1] == "text of paragraph 1"
    print("test 4 passed: extra text before P1")

    print("all 4 tests passed")

# result of the last run:
# test 1 passed: correct essay
# test 2 passed: missing P7
# test 3 passed: bold marks
# test 4 passed: extra text before P1
# all 4 tests passed
