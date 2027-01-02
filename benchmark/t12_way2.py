# T12 and T13
# way 2 checkers: each one reads ONE paragraph and returns True (pass) or False (fail)
# the paragraph comes from split() in t10_paragraphs.py, so its mark ("P3:") is already removed
# a missing paragraph is handled by the scorer: all its rules fail

import re


def relation_ok(count, relation, n):
    # "at least n" or "fewer than n"
    return count >= n if relation == "at least" else count < n


def sentences(par, relation, n):
    # "P5 has at least / fewer than n sentences."
    # a sentence ends with . ! or ?. pieces with no letter or digit are not counted
    pieces = [p for p in re.split(r"[.!?]+", par) if re.search(r"[A-Za-z0-9]", p)]
    return relation_ok(len(pieces), relation, n)


def words(par, relation, n):
    # "P7 has at least / fewer than n words."
    return relation_ok(len(re.findall(r"[A-Za-z0-9']+", par)), relation, n)


def first_word(par, word):
    # "P2 starts with the word X." quotes or stars before the word are skipped
    first = re.match(r"\W*(\w+)", par)
    return bool(first) and first.group(1).lower() == word


def placeholders(par, n):
    # "P6 has at least n placeholders in square brackets, such as [name]."
    return len(re.findall(r"\[[^\[\]]+\]", par)) >= n


def bullets(par, n):
    # "P9 has exactly n bullet points." a bullet point is a line that starts with "- "
    return len(re.findall(r"^[ \t]*- ", par, re.M)) == n


def highlights(par, n):
    # "P4 has at least n highlighted parts in single asterisks, such as *this part*."
    return len(re.findall(r"\*[^\n*]+\*", par)) >= n


def end_phrase(par, phrase):
    # "P8 ends with the exact phrase X." case does not matter. a last . ! ? quote or star after it is allowed
    return par.strip().lower().rstrip(".!?\"'* ").endswith(phrase)


def quotes(par):
    # "P6 is wrapped in double quotation marks." straight or curly quotes
    p = par.strip()
    return len(p) > 1 and p[0] in '"“' and p[-1] in '"”'


def capital_words(par, n):
    # "P3 has at least n words in all capital letters." 1-letter words like "I" or "A" do not count
    return len(re.findall(r"\b[A-Z]{2,}\b", par)) >= n


def all_capitals(par):
    # "P1 is written in all capital letters."
    return par == par.upper() and bool(re.search(r"[A-Z]", par))


def all_lowercase(par):
    # "P3 is written in all lowercase letters."
    return par == par.lower() and bool(re.search(r"[a-z]", par))


def no_commas(par):
    # "P5 has no commas."
    return "," not in par


# T13: my 3 ideas

def no_double_letters(par):
    # "P10 has no words with double letters, such as book or apple."
    return not re.search(r"([a-z])\1", par.lower())


def first_person(par):
    # 'P4 is written in the first person. Use "I" or "we", and do not use "you".'
    p = par.lower()
    return bool(re.search(r"\b(i|we)\b", p)) and not re.search(r"\byou\b", p)


def second_person(par):
    # 'P4 is written in the second person. Use "you", and do not use "I", "me", "my", "we", "us" or "our".'
    p = par.lower()
    return bool(re.search(r"\byou\b", p)) and not re.search(r"\b(i|me|my|we|us|our)\b", p)


# number words below 10, and number words for 10 and above
SMALL = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
BIG = ["ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen",
       "nineteen", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety",
       "hundred", "thousand", "million"]


def number_format(par, n):
    # "P6 has at least n numbers. Write numbers below 10 as words and numbers 10 and above as digits."
    p = par.lower()
    digits = re.findall(r"\b\d+\b", p)
    small_words = re.findall(r"\b(" + "|".join(SMALL) + r")\b", p)
    big_words = re.findall(r"\b(" + "|".join(BIG) + r")\b", p)
    # wrong: a digit below 10 (for example 3), or a number word for 10 and above (for example twelve)
    # below 10 = 1 digit after leading zeros are removed. no int(), because a very long
    # digit run (a runaway answer in T26) is too long for int()
    wrong = [d for d in digits if len(d.lstrip("0") or "0") == 1] + big_words
    return len(digits) + len(small_words) >= n and not wrong


# tests. they run only with: python t12_way2.py
if __name__ == "__main__":
    # each checker: 1 pass test (True) and 1 fail test (False)

    # "One. Two! Three?" has 3 sentences
    assert sentences("One. Two! Three?", "at least", 3) is True
    assert sentences("One. Two! Three?", "fewer than", 3) is False
    print("sentences passed")

    # "The cat sat on the mat." has 6 words
    assert words("The cat sat on the mat.", "at least", 6) is True
    assert words("The cat sat on the mat.", "fewer than", 6) is False
    print("words passed")

    # the quote mark before "However" is skipped
    assert first_word('"However, the sky is blue."', "however") is True
    assert first_word('"However, the sky is blue."', "today") is False
    print("first_word passed")

    # 2 placeholders
    assert placeholders("Send it to [name] at [address].", 2) is True
    assert placeholders("Send it to [name] at [address].", 3) is False
    print("placeholders passed")

    # 3 bullet points after 1 normal line
    assert bullets("Intro line.\n- one\n- two\n- three", 3) is True
    assert bullets("Intro line.\n- one\n- two\n- three", 2) is False
    print("bullets passed")

    # 2 highlighted parts
    assert highlights("This is *key* and *also key*.", 2) is True
    assert highlights("This is *key* and *also key*.", 3) is False
    print("highlights passed")

    # the last "." after the phrase is allowed
    assert end_phrase("We saw it all and that is the key point.", "and that is the key point") is True
    assert end_phrase("We saw it all and that is the key point.", "now we know why") is False
    print("end_phrase passed")

    assert quotes('"All of this is true."') is True
    assert quotes("All of this is true.") is False
    print("quotes passed")

    # SUN and MOON count. "I" does not
    assert capital_words("The SUN and the MOON shine. I see.", 2) is True
    assert capital_words("The SUN and the MOON shine. I see.", 3) is False
    print("capital_words passed")

    assert all_capitals("THE SUN IS HOT.") is True
    assert all_capitals("The sun is hot.") is False
    print("all_capitals passed")

    assert all_lowercase("the sun is hot.") is True
    assert all_lowercase("The sun is hot.") is False
    print("all_lowercase passed")

    assert no_commas("No commas here.") is True
    assert no_commas("Yes, a comma.") is False
    print("no_commas passed")

    # T13 tests
    # "moon" has a double o
    assert no_double_letters("The sun is hot.") is True
    assert no_double_letters("The moon is bright.") is False
    print("no_double_letters passed")

    assert first_person("I think we can win.") is True
    assert first_person("I think you can win.") is False
    print("first_person passed")

    assert second_person("You can see the sky.") is True
    assert second_person("You and I can see the sky.") is False
    print("second_person passed")

    # pass: "three" (below 10, as a word) and "12" (10 and above, as digits)
    # fail: "3" must be a word, and "twelve" must be digits
    assert number_format("There are three cats and 12 dogs.", 2) is True
    assert number_format("There are 3 cats and twelve dogs.", 2) is False
    print("number_format passed")

    print("all 32 tests passed")

# result of the last run:
# sentences passed
# words passed
# first_word passed
# placeholders passed
# bullets passed
# highlights passed
# end_phrase passed
# quotes passed
# capital_words passed
# all_capitals passed
# all_lowercase passed
# no_commas passed

# no_double_letters passed
# first_person passed
# second_person passed
# number_format passed
# all 32 tests passed
