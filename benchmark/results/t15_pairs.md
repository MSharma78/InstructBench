# T15: All 120 pairs of Way 2 types

16 Way 2 types, each paired with every other type once: 16 × 15 ÷ 2 = 120 pairs. n x (n-1) / 2 

- **clash:** 4 pairs. These are in `t15_clash.py`.
- **T16:** 2 pairs. They clash only with some words or numbers, so T16 checks them.
- **no clash:** 114 pairs.

| # | Type A | Type B | Result | Reason |
|---|---|---|---|---|
| 1 | sentences | words | T16 | Possible with most numbers, for example 3 sentences and 60 words. T16 checks the numbers. |
| 2 | sentences | first_word | no clash | Both can be true at once. |
| 3 | sentences | placeholders | no clash | Both can be true at once. |
| 4 | sentences | bullets | no clash | Both can be true at once. |
| 5 | sentences | highlights | no clash | Both can be true at once. |
| 6 | sentences | end_phrase | no clash | Both can be true at once. |
| 7 | sentences | quotes | no clash | Both can be true at once. |
| 8 | sentences | capital_words | no clash | Both can be true at once. |
| 9 | sentences | all_capitals | no clash | Both can be true at once. |
| 10 | sentences | all_lowercase | no clash | Both can be true at once. |
| 11 | sentences | no_commas | no clash | Both can be true at once. |
| 12 | sentences | no_double_letters | no clash | Both can be true at once. |
| 13 | sentences | first_person | no clash | Both can be true at once. |
| 14 | sentences | second_person | no clash | Both can be true at once. |
| 15 | sentences | number_format | no clash | Both can be true at once. |
| 16 | words | first_word | no clash | Both can be true at once. |
| 17 | words | placeholders | no clash | Safe with the T08 ranges. |
| 18 | words | bullets | no clash | Safe with the T08 ranges: "fewer than" is at least 120 words. |
| 19 | words | highlights | no clash | Safe with the T08 ranges. |
| 20 | words | end_phrase | no clash | Both can be true at once. |
| 21 | words | quotes | no clash | Both can be true at once. |
| 22 | words | capital_words | no clash | Safe with the T08 ranges. |
| 23 | words | all_capitals | no clash | Both can be true at once. |
| 24 | words | all_lowercase | no clash | Both can be true at once. |
| 25 | words | no_commas | no clash | Both can be true at once. |
| 26 | words | no_double_letters | no clash | Harder with many words, but possible. |
| 27 | words | first_person | no clash | Both can be true at once. |
| 28 | words | second_person | no clash | Both can be true at once. |
| 29 | words | number_format | no clash | Safe with the T08 ranges. |
| 30 | first_word | placeholders | no clash | Both can be true at once. |
| 31 | first_word | bullets | no clash | The paragraph starts with the word, then the bullet points follow. |
| 32 | first_word | highlights | no clash | Both can be true at once. |
| 33 | first_word | end_phrase | no clash | Both can be true at once. |
| 34 | first_word | quotes | no clash | first_word skips the opening quote. |
| 35 | first_word | capital_words | no clash | Both can be true at once. |
| 36 | first_word | all_capitals | no clash | first_word ignores case: HOWEVER counts as however. |
| 37 | first_word | all_lowercase | no clash | All first words are lowercase already. |
| 38 | first_word | no_commas | no clash | "however" is often followed by a comma, but the comma can be left out. |
| 39 | first_word | no_double_letters | no clash | None of the 10 first words has double letters (T08). |
| 40 | first_word | first_person | no clash | Both can be true at once. |
| 41 | first_word | second_person | no clash | Both can be true at once. |
| 42 | first_word | number_format | no clash | Both can be true at once. |
| 43 | placeholders | bullets | no clash | Both can be true at once. |
| 44 | placeholders | highlights | no clash | Both can be true at once. |
| 45 | placeholders | end_phrase | no clash | Both can be true at once. |
| 46 | placeholders | quotes | no clash | Both can be true at once. |
| 47 | placeholders | capital_words | no clash | Both can be true at once. |
| 48 | placeholders | all_capitals | no clash | [NAME] still counts as a placeholder. |
| 49 | placeholders | all_lowercase | no clash | [name] is lowercase. |
| 50 | placeholders | no_commas | no clash | Both can be true at once. |
| 51 | placeholders | no_double_letters | no clash | Both can be true at once. |
| 52 | placeholders | first_person | no clash | Both can be true at once. |
| 53 | placeholders | second_person | no clash | Both can be true at once. |
| 54 | placeholders | number_format | no clash | Both can be true at once. |
| 55 | bullets | highlights | no clash | Both can be true at once. |
| 56 | bullets | end_phrase | no clash | The last bullet point can end with the phrase. |
| 57 | bullets | quotes | **clash** | The closing quote would sit after the last bullet point. |
| 58 | bullets | capital_words | no clash | Both can be true at once. |
| 59 | bullets | all_capitals | no clash | Both can be true at once. |
| 60 | bullets | all_lowercase | no clash | Both can be true at once. |
| 61 | bullets | no_commas | no clash | Both can be true at once. |
| 62 | bullets | no_double_letters | no clash | Both can be true at once. |
| 63 | bullets | first_person | no clash | Both can be true at once. |
| 64 | bullets | second_person | no clash | Both can be true at once. |
| 65 | bullets | number_format | no clash | Both can be true at once. |
| 66 | highlights | end_phrase | no clash | Both can be true at once. |
| 67 | highlights | quotes | no clash | Both can be true at once. |
| 68 | highlights | capital_words | no clash | Both can be true at once. |
| 69 | highlights | all_capitals | no clash | Both can be true at once. |
| 70 | highlights | all_lowercase | no clash | Both can be true at once. |
| 71 | highlights | no_commas | no clash | Both can be true at once. |
| 72 | highlights | no_double_letters | no clash | Both can be true at once. |
| 73 | highlights | first_person | no clash | Both can be true at once. |
| 74 | highlights | second_person | no clash | Both can be true at once. |
| 75 | highlights | number_format | no clash | Both can be true at once. |
| 76 | end_phrase | quotes | no clash | end_phrase allows the closing quote. |
| 77 | end_phrase | capital_words | no clash | Both can be true at once. |
| 78 | end_phrase | all_capitals | no clash | end_phrase ignores case. |
| 79 | end_phrase | all_lowercase | no clash | Both can be true at once. |
| 80 | end_phrase | no_commas | no clash | None of the 5 end phrases has a comma (T08). |
| 81 | end_phrase | no_double_letters | no clash | None of the 5 end phrases has double letters (T08). |
| 82 | end_phrase | first_person | no clash | No end phrase has "you". |
| 83 | end_phrase | second_person | T16 | The phrase "now we know why" has "we", which second person forbids. The other 4 phrases are fine. |
| 84 | end_phrase | number_format | no clash | Both can be true at once. |
| 85 | quotes | capital_words | no clash | Both can be true at once. |
| 86 | quotes | all_capitals | no clash | Both can be true at once. |
| 87 | quotes | all_lowercase | no clash | Both can be true at once. |
| 88 | quotes | no_commas | no clash | Both can be true at once. |
| 89 | quotes | no_double_letters | no clash | Both can be true at once. |
| 90 | quotes | first_person | no clash | Both can be true at once. |
| 91 | quotes | second_person | no clash | Both can be true at once. |
| 92 | quotes | number_format | no clash | Both can be true at once. |
| 93 | capital_words | all_capitals | no clash | Every word is in capitals, so there are many capital words. |
| 94 | capital_words | all_lowercase | **clash** | Capital words are not allowed in a lowercase paragraph. |
| 95 | capital_words | no_commas | no clash | Both can be true at once. |
| 96 | capital_words | no_double_letters | no clash | Both can be true at once. |
| 97 | capital_words | first_person | no clash | Both can be true at once. |
| 98 | capital_words | second_person | no clash | Both can be true at once. |
| 99 | capital_words | number_format | no clash | Both can be true at once. |
| 100 | all_capitals | all_lowercase | **clash** | A paragraph cannot be both. |
| 101 | all_capitals | no_commas | no clash | Both can be true at once. |
| 102 | all_capitals | no_double_letters | no clash | Both can be true at once. |
| 103 | all_capitals | first_person | no clash | The checker ignores case: I and WE count. |
| 104 | all_capitals | second_person | no clash | The checker ignores case: YOU counts. |
| 105 | all_capitals | number_format | no clash | The checker ignores case: THREE counts as three. |
| 106 | all_lowercase | no_commas | no clash | Both can be true at once. |
| 107 | all_lowercase | no_double_letters | no clash | Both can be true at once. |
| 108 | all_lowercase | first_person | no clash | "i" and "we" in lowercase count. |
| 109 | all_lowercase | second_person | no clash | Both can be true at once. |
| 110 | all_lowercase | number_format | no clash | Digits and number words have no capitals. |
| 111 | no_commas | no_double_letters | no clash | Both can be true at once. |
| 112 | no_commas | first_person | no clash | Both can be true at once. |
| 113 | no_commas | second_person | no clash | Both can be true at once. |
| 114 | no_commas | number_format | no clash | Both can be true at once. |
| 115 | no_double_letters | first_person | no clash | Both can be true at once. |
| 116 | no_double_letters | second_person | no clash | Both can be true at once. |
| 117 | no_double_letters | number_format | no clash | "three" has a double e, but the model can use other numbers. |
| 118 | first_person | second_person | **clash** | First person forbids "you". Second person needs it. |
| 119 | first_person | number_format | no clash | Both can be true at once. |
| 120 | second_person | number_format | no clash | Both can be true at once. |
