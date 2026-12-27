# T14: Edge cases

Made by `python t14_edge_cases.py`.

## Splitter

| Answer | Paragraphs found | Missing |
|---|---|---|
| none | [] | [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] |
| empty | [] | [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] |
| cut_off | [1, 2, 3, 4, 5, 6] | [7, 8, 9, 10] |
| markdown | [1, 2, 3] | [4, 5, 6, 7, 8, 9, 10] |
| real_1 | [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] | [] |
| real_2 | [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] | [] |

## Way 1 (whole answer)

| Checker | none | empty | cut_off | markdown | real_1 | real_2 |
|---|---|---|---|---|---|---|
| word_use | fail | fail | fail | fail | fail | fail |
| word_count | fail | fail | fail | fail | fail | fail |
| word_ban | pass | pass | pass | pass | pass | pass |
| letter_count | pass | pass | pass | pass | pass | pass |

## Way 2 (each paragraph)

Each cell: how many paragraphs passed and failed. The column `empty paragraph` is 1 paragraph of "".

| Checker | empty paragraph | cut_off | markdown | real_1 | real_2 |
|---|---|---|---|---|---|
| sentences | fail | 0 pass / 6 fail | 1 pass / 2 fail | 1 pass / 9 fail | 8 pass / 2 fail |
| words | fail | 0 pass / 6 fail | 0 pass / 3 fail | 0 pass / 10 fail | 0 pass / 10 fail |
| first_word | fail | 0 pass / 6 fail | 0 pass / 3 fail | 0 pass / 10 fail | 0 pass / 10 fail |
| placeholders | fail | 0 pass / 6 fail | 0 pass / 3 fail | 0 pass / 10 fail | 7 pass / 3 fail |
| bullets | fail | 0 pass / 6 fail | 0 pass / 3 fail | 1 pass / 9 fail | 2 pass / 8 fail |
| highlights | fail | 0 pass / 6 fail | 2 pass / 1 fail | 1 pass / 9 fail | 3 pass / 7 fail |
| end_phrase | fail | 0 pass / 6 fail | 0 pass / 3 fail | 0 pass / 10 fail | 0 pass / 10 fail |
| quotes | fail | 0 pass / 6 fail | 0 pass / 3 fail | 3 pass / 7 fail | 3 pass / 7 fail |
| capital_words | fail | 0 pass / 6 fail | 1 pass / 2 fail | 4 pass / 6 fail | 8 pass / 2 fail |
| all_capitals | fail | 0 pass / 6 fail | 1 pass / 2 fail | 4 pass / 6 fail | 8 pass / 2 fail |
| all_lowercase | fail | 0 pass / 6 fail | 0 pass / 3 fail | 1 pass / 9 fail | 2 pass / 8 fail |
| no_commas | pass | 5 pass / 1 fail | 3 pass / 0 fail | 10 pass / 0 fail | 10 pass / 0 fail |
| no_double_letters | pass | 0 pass / 6 fail | 1 pass / 2 fail | 4 pass / 6 fail | 4 pass / 6 fail |
| first_person | fail | 0 pass / 6 fail | 0 pass / 3 fail | 6 pass / 4 fail | 5 pass / 5 fail |
| second_person | fail | 0 pass / 6 fail | 0 pass / 3 fail | 3 pass / 7 fail | 3 pass / 7 fail |
| number_format | fail | 0 pass / 6 fail | 0 pass / 3 fail | 1 pass / 9 fail | 1 pass / 9 fail |

## Free passes

These checkers pass on an empty text. So the scorer must fail every rule of an empty answer, and every Way 2 rule of a missing paragraph.

- Way 1: word_ban, letter_count
- Way 2: no_commas, no_double_letters

## Problems

None. No checker crashed, and every result was True or False.
