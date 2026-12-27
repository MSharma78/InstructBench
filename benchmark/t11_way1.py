# T11
# way 1 checkers: each one reads the whole answer and returns True (pass) or False (fail)
# the whole answer counts, also text before P1 or after P10
# upper and lower case do not matter: "RIVER" counts as "river"

import re


def count_word(answer, word):
    # how many times the exact word appears. \b = word edge, so "rivers" does not count for "river"
    return len(re.findall(rf"\b{word}\b", answer or "", re.I))


def word_use(answer, word):
    # "Use the exact word X at least once."
    return count_word(answer, word) >= 1


def word_count(answer, word, n):
    # "Use the exact word X at least n times."
    return count_word(answer, word) >= n


def word_ban(answer, word):
    # "Do not use the word X."
    return count_word(answer, word) == 0


def letter_count(answer, letter, n):
    # "Use the letter X fewer than n times." counts the letter inside every word
    return (answer or "").lower().count(letter) < n


# tests. they run only with: python t11_way1.py
if __name__ == "__main__":
    text = "P1: The RIVER runs past the garden. A garden is green.\nP2: Rivers flow. The garden is big."

    # word_use: "river" is there (as RIVER). "lamp" is not
    assert word_use(text, "river") is True
    assert word_use(text, "lamp") is False
    print("word_use passed")

    # word_count: "garden" is there 3 times. at least 3 passes, at least 4 fails
    assert word_count(text, "garden", 3) is True
    assert word_count(text, "garden", 4) is False
    print("word_count passed")

    # word_ban: "sweet" is not there. "garden" is there
    assert word_ban(text, "sweet") is True
    assert word_ban(text, "garden") is False
    print("word_ban passed")

    # letter_count: "z" is not there, so fewer than 5 passes. "g" is there 5 times, so fewer than 5 fails
    assert letter_count(text, "z", 5) is True
    assert letter_count(text, "g", 5) is False
    print("letter_count passed")

    print("all 8 tests passed")

# result of the last run:
# word_use passed
# word_count passed
# word_ban passed
# letter_count passed
# all 8 tests passed
