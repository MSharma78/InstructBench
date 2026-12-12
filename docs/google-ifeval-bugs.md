# Bugs I Found in Google's IFEval Code

All line numbers are in `instruction_following_eval/instructions.py` (Google's official IFEval code).

## 1. The letter checker picks a random letter for `#` and `!`

- **Where:** `LetterFrequencyChecker.build_description`, line 1343
- **Found in:** Stage 1 (IFEval replication)
- **What happens:** The checker accepts only the letters a–z. Prompts 1122 (`#`) and 1129 (`!`) ask for other characters. For those, the checker picks a random letter (`random.choice(list(string.ascii_letters))`) and counts that letter instead.
- **Effect:** These 2 checks never test `#` or `!`, and the score can change by 1 prompt between runs.
- **My fix:** `random.seed(0)` before each check, so every run gives the same score. In Stage 2, the letter instruction uses only a–z.
- **Known?** Google issue [#3427](https://github.com/google-research/google-research/issues/3427) covers prompt 1122. I added prompt 1129 in a comment.

## 2. The paragraph instruction can ask for paragraph 5 out of 4

- **Where:** `ParagraphFirstWordCheck.build_description`, line 937
- **Found in:** Stage 2, TASK-005 (prompt builder)
- **What happens:** When no setting is given, the code picks the paragraph number with `random.randint(1, self._num_paragraphs + 1)`. `randint` includes both ends, so it can pick 1 more than the number of paragraphs. Example: "There should be 4 paragraphs ... Paragraph 5 must start with word medium."
- **Effect:** No answer can pass this instruction.
- **My fix:** `ok()` in `stage2/compose.py` throws away any prompt where the paragraph number is bigger than the paragraph count.

## 3. The sentence instruction can ask for "less than 1 sentence"

- **Where:** `NumberOfSentences.build_description`, line 190
- **Found in:** Stage 2, TASK-007 (prompt test)
- **What happens:** When no setting is given, the code picks the number with `random.randint(1, _MAX_NUM_SENTENCES)` and the relation "less than" or "at least" at random. So it can ask for "less than 1 sentence".
- **Effect:** Every answer has at least 1 sentence, so no answer can pass this instruction.
- **My fix:** `ok()` in `stage2/compose.py` throws away any prompt with "less than 1 sentence".

## 4. An answer with no words passes the language checks

- **Where:** `ResponseLanguageChecker.check_following` (line 159), `CapitalLettersEnglishChecker.check_following` (line 1417), `LowercaseLettersEnglishChecker.check_following` (line 1449)
- **Found in:** Stage 2, TASK-013 (scoring)
- **What happens:** These checks use `langdetect` to find the answer's language. When the answer has no letters, `langdetect` fails, and the code counts the instruction as followed (`return True`). Example: IFEval prompt 2225 asks for an answer in Korean. Llama 3.3 70B answered only `, . , . , , . , . , .` and it passed.
- **Effect:** An empty or broken answer can pass a language instruction. The score goes up by mistake.
- **My fix:** none yet. It affects 1 answer in the pilot.

## Note

Bugs 2 and 3 only happen when the code picks settings at random, which is what Stage 2 does to build new prompts. The 541 original IFEval prompts have fixed settings, so they are not affected.
