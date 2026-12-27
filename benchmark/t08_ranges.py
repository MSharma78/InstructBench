# T08
# the values the prompt builder can pick for the {...} parts in t06_wording.py
# (low, high) = pick a whole number from low to high, both included

# way 1
RANGES_WAY1 = {
    # "Use the exact word X at least n times"
    "word_count": (2, 4),
    # "Use the letter X fewer than n times"
    "letter_count": (5, 15),
}

# rare letters only. a common letter like "e" appears hundreds of times in any essay
LETTERS = ["j", "q", "x", "z"]

# way 2: for one paragraph
RANGES_WAY2 = {
    # "P3 has at least n sentences" / "P3 has fewer than n sentences"
    "sentences_at_least": (2, 4),
    "sentences_fewer_than": (5, 8),
    # "P3 has at least n words" / "P3 has fewer than n words"
    "words_at_least": (40, 100),
    "words_fewer_than": (120, 200),
    "placeholders": (1, 3),
    "bullets": (2, 4),
    "highlights": (1, 3),
    "capital_words": (2, 5),
    "number_format": (2, 4),
}

# the builder picks "at least" or "fewer than" with the same chance
RELATIONS = ["at least", "fewer than"]

# "P3 starts with the word X". no double letters, so they work with the no_double_letters rule
FIRST_WORDS = ["however", "today", "first", "next", "also", "often", "sometimes", "meanwhile", "later", "now"]

# "P3 ends with the exact phrase X". no commas and no double letters
END_PHRASES = [
    "and that is the key point",
    "this is how it works",
    "that is the whole story",
    "now we know why",
    "this is worth knowing",
]

# T09: how many of each way 1 type go into one prompt
MIX_WAY1_ONLY = {"word_use": 60, "word_count": 20, "word_ban": 16, "letter_count": 4}
MIX_MIXED = {"word_use": 30, "word_count": 10, "word_ban": 8, "letter_count": 2}
