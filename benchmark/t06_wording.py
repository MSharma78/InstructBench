# T06
# the fixed sentence for each instruction type
# {...} parts are filled in by the prompt builder (T18). their number ranges are T08

# the start of every prompt. it is not one of the 100 rules
FRAME = (
    "Write an essay that explains {topic}. "
    "Write exactly 10 paragraphs. Start each paragraph on a new line with its mark: P1:, P2:, and so on up to P10:. "
    "Follow all of these rules:"
)

# way 1: the rule is for the whole essay. {word} comes from t05_words.py
WAY1 = {
    "word_use": 'Use the exact word "{word}" at least once.',
    "word_count": 'Use the exact word "{word}" at least {n} times.',
    "word_ban": 'Do not use the word "{word}".',
    "letter_count": 'Use the letter "{letter}" fewer than {n} times.',
}

# way 2: the rule is for one paragraph, P{p}
# {relation} is "at least" or "fewer than"
WAY2 = {
    "sentences": "P{p} has {relation} {n} sentences.",
    "words": "P{p} has {relation} {n} words.",
    "first_word": 'P{p} starts with the word "{word}".',
    "placeholders": "P{p} has at least {n} placeholders in square brackets, such as [name].",
    "bullets": 'P{p} has exactly {n} bullet points. Start each bullet point on a new line with "- ".',
    "highlights": "P{p} has at least {n} highlighted parts in single asterisks, such as *this part*.",
    "end_phrase": 'P{p} ends with the exact phrase "{phrase}".',
    "quotes": "P{p} is wrapped in double quotation marks.",
    "capital_words": "P{p} has at least {n} words in all capital letters.",
    "all_capitals": "P{p} is written in all capital letters.",
    "all_lowercase": "P{p} is written in all lowercase letters.",
    "no_commas": "P{p} has no commas.",
    "no_double_letters": 'P{p} has no words with double letters, such as "book" or "apple".',
    # person is 1 type with 2 versions. the builder picks one
    "first_person": 'P{p} is written in the first person. Use "I" or "we", and do not use "you".',
    "second_person": 'P{p} is written in the second person. Use "you", and do not use "I", "me", "my", "we", "us" or "our".',
    "number_format": "P{p} has at least {n} numbers. Write numbers below 10 as words and numbers 10 and above as digits.",
}
