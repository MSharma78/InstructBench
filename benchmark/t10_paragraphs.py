# T10
# paragraph splitter: cuts an answer into P1 to P10
# the way 2 checkers need it, because each way 2 rule checks only one paragraph

import re

# a mark at the start of a line: "P3:", "**P3:**", "## P3:", "p3:" (all lowercase answers) or '"P3:' (T22: a quote before the mark)
MARK = re.compile(r"^[*#\s]*([\"“]?)P(\d+)[*\s]*:[*]*\s*", re.M | re.I)


def split(answer):
    """Cuts an answer into paragraphs. Returns {number: text} and the list of missing numbers."""
    paragraphs = {}
    marks = list(MARK.finditer(answer or ""))

    for i, mark in enumerate(marks):
        number = int(mark.group(2))
        # the paragraph runs from the end of its mark to the start of the next mark
        end = marks[i + 1].start() if i + 1 < len(marks) else len(answer)
        # if a number comes twice, keep the first one
        # mark.group(1) = a quote before the mark ("P3:), put back at the start of the paragraph
        if number not in paragraphs:
            paragraphs[number] = mark.group(1) + answer[mark.end():end].strip()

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

    # test 5 (T22): a quote before the mark, for example "P3:. the quote must move into the paragraph
    paras, missing = split('"P1: one"\n"P2: two"')
    assert paras[1] == '"one"' and paras[2] == '"two"'
    print("test 5 passed: quote before the mark")

    print("all 5 tests passed")

# result of the last run:
# test 1 passed: correct essay
# test 2 passed: missing P7
# test 3 passed: bold marks
# test 4 passed: extra text before P1
# test 5 passed: quote before the mark
# all 5 tests passed
