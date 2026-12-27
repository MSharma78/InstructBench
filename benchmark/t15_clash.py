# T15
# way 2 clash list: types that cannot be in the same paragraph
# only type clashes. clashes that depend on words or numbers are in t16_allclashes.py

# not clashes, because of choices in t12_way2.py:
#   quotes + first_word   first_word skips the opening quote
#   quotes + end_phrase   end_phrase allows the closing quote

CLASHES = [
    # a paragraph cannot be both
    {"all_capitals", "all_lowercase"},
    # capital words are not allowed in a lowercase paragraph
    {"all_lowercase", "capital_words"},
    # first person forbids "you", second person needs it
    {"first_person", "second_person"},
    # the closing quote would sit after the last bullet point
    {"quotes", "bullets"},
]


def clashes(a, b):
    """True if type a and type b cannot be in the same paragraph."""
    # the same type twice in one paragraph is also not allowed
    return a == b or {a, b} in CLASHES
