# T18: Perfect-answer test

Made by `python t18_perfect.py`.

1,000 test prompts from `t17_builder.py`. Code wrote a perfect essay for each, and the checkers graded every rule.

| Kind | Prompts | Perfect essay passed all 100 rules |
|---|---|---|
| way1 | 334 | 334 |
| way2 | 333 | 333 |
| mixed | 333 | 333 |

## Failed rules

None. Every prompt can be passed.

## Sample: way1 (topic: how rainbows form)

```
P1: This part is about a few things. It is about the chest and the fence and the actor. It is about the museum and the magnet and the hospital. It is about the weaver and the picnic and the carpet. It is about the backpack and the anthem and the baker. It is about the shovel.

P2: This part is about a few things. It is about the student and the lemon and the actor. It is about the museum and the jeans and the hospital. It is about the weaver and the pilot and the carpet. It is about the backpack and the anthem and the baker. It is about the shovel.

P3: This part is about a few things. It is about the carnival and the desk and the dictionary. It is about the museum and the stamp and the hospital. It is about the sunflower and the pitcher and the carpet. It is about the guitar and the anthem and the baker.

P4: This part is about a few things. It is about the plain and the hat and the camel. It is about the vinegar and the stamp and the hospital. It is about the toaster and the cracker and the carpet. It is about the fear and the neighbor and the baker.

P5: This part is about a few things. It is about the oak and the taste and the string. It is about the picture and the stamp and the sponge. It is about the whiteboard and the envelope and the paint. It is about the fear and the potato and the mechanic.

P6: This part is about a few things. It is about the oak and the snow and the cucumber. It is about the sculpture and the pasta and the wrist. It is about the swamp and the vulture and the fable. It is about the fear and the hedgehog and the avenue.

P7: This part is about a few things. It is about the ridge and the hamster and the map. It is about the mop and the thermos and the trophy. It is about the light and the seal and the evening. It is about the gift and the trail and the avenue.

P8: This part is about a few things. It is about the poet and the lizard and the screw. It is about the magnet and the thermos and the mist. It is about the cedar and the seal and the radio. It is about the gift and the trail and the avenue.

P9: This part is about a few things. It is about the rhino and the lizard and the band. It is about the magnet and the thermos and the flour. It is about the tongue and the seal and the radio. It is about the swing and the trail and the festival.

P10: This part is about a few things. It is about the moment and the lizard and the museum. It is about the magnet and the thermos and the key. It is about the raven and the seal and the necklace. It is about the anthem and the trail and the leopard.
```

| # | Rule | Pass |
|---|---|---|
| 1 | Use the exact word "chest" at least once. | yes |
| 2 | Do not use the word "bowl". | yes |
| 3 | Use the exact word "student" at least once. | yes |
| 4 | Use the exact word "carnival" at least once. | yes |
| 5 | Do not use the word "badger". | yes |
| 6 | Do not use the word "canyon". | yes |
| 7 | Use the exact word "plain" at least once. | yes |
| 8 | Do not use the word "chance". | yes |
| 9 | Use the exact word "oak" at least 2 times. | yes |
| 10 | Use the letter "q" fewer than 12 times. | yes |
| 11 | Do not use the word "pelican". | yes |
| 12 | Use the exact word "ridge" at least once. | yes |
| 13 | Use the exact word "poet" at least once. | yes |
| 14 | Use the exact word "rhino" at least once. | yes |
| 15 | Use the exact word "moment" at least once. | yes |
| 16 | Use the exact word "fence" at least once. | yes |
| 17 | Use the exact word "lemon" at least once. | yes |
| 18 | Use the exact word "desk" at least once. | yes |
| 19 | Use the exact word "hat" at least once. | yes |
| 20 | Use the exact word "taste" at least once. | yes |
| 21 | Use the exact word "snow" at least once. | yes |
| 22 | Use the exact word "hamster" at least once. | yes |
| 23 | Use the exact word "lizard" at least 3 times. | yes |
| 24 | Use the letter "j" fewer than 13 times. | yes |
| 25 | Use the exact word "actor" at least 2 times. | yes |
| 26 | Use the exact word "dictionary" at least once. | yes |
| 27 | Do not use the word "friend". | yes |
| 28 | Use the exact word "camel" at least once. | yes |
| 29 | Use the exact word "string" at least once. | yes |
| 30 | Do not use the word "ear". | yes |
| 31 | Use the exact word "cucumber" at least once. | yes |
| 32 | Use the exact word "map" at least once. | yes |
| 33 | Use the exact word "screw" at least once. | yes |
| 34 | Use the exact word "band" at least once. | yes |
| 35 | Do not use the word "omelet". | yes |
| 36 | Use the exact word "museum" at least 4 times. | yes |
| 37 | Use the exact word "vinegar" at least once. | yes |
| 38 | Use the exact word "picture" at least once. | yes |
| 39 | Use the exact word "sculpture" at least once. | yes |
| 40 | Do not use the word "lion". | yes |
| 41 | Use the exact word "mop" at least once. | yes |
| 42 | Do not use the word "photo". | yes |
| 43 | Use the exact word "magnet" at least 4 times. | yes |
| 44 | Use the exact word "jeans" at least once. | yes |
| 45 | Use the letter "x" fewer than 15 times. | yes |
| 46 | Do not use the word "paper". | yes |
| 47 | Use the exact word "stamp" at least 3 times. | yes |
| 48 | Do not use the word "clay". | yes |
| 49 | Use the exact word "pasta" at least once. | yes |
| 50 | Use the exact word "thermos" at least 4 times. | yes |
| 51 | Use the exact word "hospital" at least 4 times. | yes |
| 52 | Use the exact word "sponge" at least once. | yes |
| 53 | Use the exact word "wrist" at least once. | yes |
| 54 | Do not use the word "wave". | yes |
| 55 | Use the exact word "trophy" at least once. | yes |
| 56 | Use the exact word "mist" at least once. | yes |
| 57 | Use the exact word "flour" at least once. | yes |
| 58 | Do not use the word "star". | yes |
| 59 | Use the exact word "key" at least once. | yes |
| 60 | Use the exact word "weaver" at least 2 times. | yes |
| 61 | Use the exact word "sunflower" at least once. | yes |
| 62 | Use the exact word "toaster" at least once. | yes |
| 63 | Use the exact word "whiteboard" at least once. | yes |
| 64 | Use the exact word "swamp" at least once. | yes |
| 65 | Use the exact word "light" at least once. | yes |
| 66 | Use the exact word "cedar" at least once. | yes |
| 67 | Use the exact word "tongue" at least once. | yes |
| 68 | Use the exact word "raven" at least once. | yes |
| 69 | Use the exact word "picnic" at least once. | yes |
| 70 | Use the exact word "pilot" at least once. | yes |
| 71 | Use the exact word "pitcher" at least once. | yes |
| 72 | Use the exact word "cracker" at least once. | yes |
| 73 | Use the exact word "envelope" at least once. | yes |
| 74 | Use the exact word "vulture" at least once. | yes |
| 75 | Use the exact word "seal" at least 4 times. | yes |
| 76 | Use the exact word "carpet" at least 4 times. | yes |
| 77 | Use the letter "z" fewer than 9 times. | yes |
| 78 | Use the exact word "paint" at least once. | yes |
| 79 | Use the exact word "fable" at least once. | yes |
| 80 | Use the exact word "evening" at least once. | yes |
| 81 | Use the exact word "radio" at least 2 times. | yes |
| 82 | Use the exact word "necklace" at least once. | yes |
| 83 | Use the exact word "backpack" at least 2 times. | yes |
| 84 | Use the exact word "guitar" at least once. | yes |
| 85 | Use the exact word "fear" at least 3 times. | yes |
| 86 | Use the exact word "gift" at least 2 times. | yes |
| 87 | Use the exact word "swing" at least once. | yes |
| 88 | Use the exact word "anthem" at least 4 times. | yes |
| 89 | Use the exact word "neighbor" at least once. | yes |
| 90 | Use the exact word "potato" at least once. | yes |
| 91 | Use the exact word "hedgehog" at least once. | yes |
| 92 | Use the exact word "trail" at least 4 times. | yes |
| 93 | Use the exact word "baker" at least 4 times. | yes |
| 94 | Use the exact word "mechanic" at least once. | yes |
| 95 | Use the exact word "avenue" at least 3 times. | yes |
| 96 | Do not use the word "rug". | yes |
| 97 | Use the exact word "festival" at least once. | yes |
| 98 | Use the exact word "leopard" at least once. | yes |
| 99 | Do not use the word "whale". | yes |
| 100 | Use the exact word "shovel" at least 2 times. | yes |

## Sample: way2 (topic: how magnets work)

```
P1: next this part is about a few things and this is *one part* and *a second part* and *a third part*. there are two of them and 12 more and four more and 40 at most and you find it here. this part is about a few more things and this part is about a few more things. this part is about a few more things and this part is about a few more things.
- a short point
- that is the whole story

P2: "TODAY THIS PART IS ABOUT A FEW THINGS. THIS IS VERY CLEAR AND TRUE NOW. THERE ARE TWO OF THEM AND 12 MORE AND FOUR MORE. WE FIND IT HERE. AND THAT IS THE KEY POINT."

P3: today this part is about a few things and write to [name] at [place] on [day]. this is *one part* and there are two of them and 12 more. we find it here and this part is about a few more things.
- a short point
- a short point
- a short point
- that is the whole story

P4: FIRST THIS PART IS ABOUT A FEW THINGS. THIS IS VERY CLEAR. WRITE TO [NAME] AT [PLACE]. THIS IS *ONE PART* AND *A SECOND PART*. THERE ARE TWO OF THEM AND 12 MORE. YOU FIND IT HERE.
- A SHORT POINT
- THIS IS HOW IT WORKS

P5: THIS PART IS ABOUT A FEW THINGS. THIS IS VERY CLEAR. WRITE TO [NAME] AT [PLACE] ON [DAY]. THIS IS *ONE PART* AND *A SECOND PART*. WE FIND IT HERE. THIS PART IS ABOUT A FEW MORE THINGS. THIS PART IS ABOUT A FEW MORE THINGS. THIS PART IS ABOUT A FEW MORE THINGS. THIS PART IS ABOUT A FEW MORE THINGS. THIS PART IS ABOUT A FEW MORE THINGS. THIS PART IS ABOUT A FEW MORE THINGS.
- A SHORT POINT
- A SHORT POINT
- A SHORT POINT
- AND THAT IS THE KEY POINT

P6: next this part is about a few things. write to [name] at [place]. there are two of them and 12 more. we find it here. now we know why.

P7: OFTEN THIS PART IS ABOUT A FEW THINGS AND WRITE TO [NAME] AT [PLACE]. THIS IS *ONE PART* AND *A SECOND PART* AND *A THIRD PART* AND THERE ARE TWO OF THEM AND 12 MORE AND FOUR MORE AND 40 AT MOST. WE FIND IT HERE.
- A SHORT POINT
- A SHORT POINT
- A SHORT POINT
- NOW WE KNOW WHY

P8: Sometimes this part is about a few things and this is VERY CLEAR AND TRUE. Write to [name] and this is *one part*. There are two of them and 12 more.
- a short point
- a short point
- that is the whole story

P9: THIS PART IS ABOUT A FEW THINGS AND THIS IS VERY CLEAR. WRITE TO [NAME] AT [PLACE] AND THERE ARE TWO OF THEM AND 12 MORE AND FOUR MORE AND 40 AT MOST. WE FIND IT HERE AND THAT IS THE KEY POINT.

P10: "NOW THIS PART IS ABOUT A FEW THINGS. THIS IS VERY CLEAR AND TRUE. THIS IS *ONE PART*. THERE ARE TWO OF THEM AND 12 MORE. WE FIND IT HERE. THIS PART IS ABOUT A FEW MORE THINGS. THIS PART IS ABOUT A FEW MORE THINGS. THIS PART IS ABOUT A FEW MORE THINGS. THIS PART IS ABOUT A FEW MORE THINGS. THIS PART IS ABOUT A FEW MORE THINGS. THIS PART IS ABOUT A FEW MORE THINGS. THIS PART IS ABOUT A FEW MORE THINGS. THIS PART IS ABOUT A FEW MORE THINGS."
```

| # | Rule | Pass |
|---|---|---|
| 1 | P2 has no commas. | yes |
| 2 | P2 has at least 3 numbers. Write numbers below 10 as words and numbers 10 and above as digits. | yes |
| 3 | P9 has fewer than 165 words. | yes |
| 4 | P6 has fewer than 190 words. | yes |
| 5 | P9 has at least 4 numbers. Write numbers below 10 as words and numbers 10 and above as digits. | yes |
| 6 | P5 has at least 3 placeholders in square brackets, such as [name]. | yes |
| 7 | P8 has fewer than 5 sentences. | yes |
| 8 | P2 has fewer than 198 words. | yes |
| 9 | P5 has at least 2 words in all capital letters. | yes |
| 10 | P3 has fewer than 6 sentences. | yes |
| 11 | P2 is wrapped in double quotation marks. | yes |
| 12 | P9 has no commas. | yes |
| 13 | P7 starts with the word "often". | yes |
| 14 | P8 ends with the exact phrase "that is the whole story". | yes |
| 15 | P2 starts with the word "today". | yes |
| 16 | P9 is written in all capital letters. | yes |
| 17 | P5 has at least 2 sentences. | yes |
| 18 | P8 has at least 2 numbers. Write numbers below 10 as words and numbers 10 and above as digits. | yes |
| 19 | P3 is written in all lowercase letters. | yes |
| 20 | P4 has at least 2 highlighted parts in single asterisks, such as *this part*. | yes |
| 21 | P4 is written in all capital letters. | yes |
| 22 | P10 is wrapped in double quotation marks. | yes |
| 23 | P1 starts with the word "next". | yes |
| 24 | P10 has no words with double letters, such as "book" or "apple". | yes |
| 25 | P10 has at least 4 words in all capital letters. | yes |
| 26 | P3 has at least 2 numbers. Write numbers below 10 as words and numbers 10 and above as digits. | yes |
| 27 | P6 has at least 2 placeholders in square brackets, such as [name]. | yes |
| 28 | P8 has fewer than 194 words. | yes |
| 29 | P5 ends with the exact phrase "and that is the key point". | yes |
| 30 | P7 has at least 3 highlighted parts in single asterisks, such as *this part*. | yes |
| 31 | P3 starts with the word "today". | yes |
| 32 | P1 has at least 4 numbers. Write numbers below 10 as words and numbers 10 and above as digits. | yes |
| 33 | P8 has at least 4 words in all capital letters. | yes |
| 34 | P4 has no commas. | yes |
| 35 | P7 has fewer than 6 sentences. | yes |
| 36 | P8 has no words with double letters, such as "book" or "apple". | yes |
| 37 | P10 is written in all capital letters. | yes |
| 38 | P5 is written in all capital letters. | yes |
| 39 | P4 starts with the word "first". | yes |
| 40 | P6 has no words with double letters, such as "book" or "apple". | yes |
| 41 | P5 has exactly 4 bullet points. Start each bullet point on a new line with "- ". | yes |
| 42 | P2 has at least 5 words in all capital letters. | yes |
| 43 | P7 has at least 4 numbers. Write numbers below 10 as words and numbers 10 and above as digits. | yes |
| 44 | P5 has at least 2 highlighted parts in single asterisks, such as *this part*. | yes |
| 45 | P8 has at least 1 highlighted parts in single asterisks, such as *this part*. | yes |
| 46 | P3 has at least 48 words. | yes |
| 47 | P5 has at least 90 words. | yes |
| 48 | P9 is written in the first person. Use "I" or "we", and do not use "you". | yes |
| 49 | P10 has at least 2 numbers. Write numbers below 10 as words and numbers 10 and above as digits. | yes |
| 50 | P7 has exactly 4 bullet points. Start each bullet point on a new line with "- ". | yes |
| 51 | P9 has at least 2 words in all capital letters. | yes |
| 52 | P1 ends with the exact phrase "that is the whole story". | yes |
| 53 | P10 has no commas. | yes |
| 54 | P2 is written in the first person. Use "I" or "we", and do not use "you". | yes |
| 55 | P1 has fewer than 6 sentences. | yes |
| 56 | P4 ends with the exact phrase "this is how it works". | yes |
| 57 | P2 is written in all capital letters. | yes |
| 58 | P6 is written in the first person. Use "I" or "we", and do not use "you". | yes |
| 59 | P4 is written in the second person. Use "you", and do not use "I", "me", "my", "we", "us" or "our". | yes |
| 60 | P3 has at least 3 placeholders in square brackets, such as [name]. | yes |
| 61 | P7 is written in all capital letters. | yes |
| 62 | P9 has no words with double letters, such as "book" or "apple". | yes |
| 63 | P8 has at least 1 placeholders in square brackets, such as [name]. | yes |
| 64 | P8 has exactly 3 bullet points. Start each bullet point on a new line with "- ". | yes |
| 65 | P7 ends with the exact phrase "now we know why". | yes |
| 66 | P2 has fewer than 8 sentences. | yes |
| 67 | P2 ends with the exact phrase "and that is the key point". | yes |
| 68 | P5 is written in the first person. Use "I" or "we", and do not use "you". | yes |
| 69 | P1 has at least 77 words. | yes |
| 70 | P1 has at least 3 highlighted parts in single asterisks, such as *this part*. | yes |
| 71 | P6 has fewer than 8 sentences. | yes |
| 72 | P1 is written in the second person. Use "you", and do not use "I", "me", "my", "we", "us" or "our". | yes |
| 73 | P7 is written in the first person. Use "I" or "we", and do not use "you". | yes |
| 74 | P4 has exactly 2 bullet points. Start each bullet point on a new line with "- ". | yes |
| 75 | P3 ends with the exact phrase "that is the whole story". | yes |
| 76 | P5 has no words with double letters, such as "book" or "apple". | yes |
| 77 | P6 ends with the exact phrase "now we know why". | yes |
| 78 | P1 is written in all lowercase letters. | yes |
| 79 | P6 has no commas. | yes |
| 80 | P10 has at least 1 highlighted parts in single asterisks, such as *this part*. | yes |
| 81 | P6 has at least 2 numbers. Write numbers below 10 as words and numbers 10 and above as digits. | yes |
| 82 | P7 has no words with double letters, such as "book" or "apple". | yes |
| 83 | P9 has fewer than 6 sentences. | yes |
| 84 | P10 is written in the first person. Use "I" or "we", and do not use "you". | yes |
| 85 | P10 has at least 89 words. | yes |
| 86 | P6 starts with the word "next". | yes |
| 87 | P1 has no words with double letters, such as "book" or "apple". | yes |
| 88 | P4 has at least 2 placeholders in square brackets, such as [name]. | yes |
| 89 | P4 has at least 2 words in all capital letters. | yes |
| 90 | P9 has at least 2 placeholders in square brackets, such as [name]. | yes |
| 91 | P1 has exactly 2 bullet points. Start each bullet point on a new line with "- ". | yes |
| 92 | P3 is written in the first person. Use "I" or "we", and do not use "you". | yes |
| 93 | P7 has at least 2 placeholders in square brackets, such as [name]. | yes |
| 94 | P6 is written in all lowercase letters. | yes |
| 95 | P4 has at least 2 numbers. Write numbers below 10 as words and numbers 10 and above as digits. | yes |
| 96 | P3 has exactly 4 bullet points. Start each bullet point on a new line with "- ". | yes |
| 97 | P3 has at least 1 highlighted parts in single asterisks, such as *this part*. | yes |
| 98 | P9 ends with the exact phrase "and that is the key point". | yes |
| 99 | P10 starts with the word "now". | yes |
| 100 | P8 starts with the word "sometimes". | yes |

## Sample: mixed (topic: why ice floats on water)

```
P1: Next this part is about a few things. It is about the marker and the necklace and the carpenter. It is about the candle and the coast and the chance. This is VERY CLEAR AND TRUE NOW. Write to [name].
- a short point
- a short point
- a short point

P2: This part is about a few things. It is about the stove and the porch and the carpenter. It is about the candle and the lobster and the harvest. There are two of them and 12 more and four more and 40 at most. You find it here.

P3: "This part is about a few things. It is about the mug and the porch and the voucher. It is about the candle and the singer and the nutmeg. This is VERY CLEAR. This is *one part* and *a second part* and *a third part*. There are two of them and 12 more."

P4: this part is about a few things. it is about the turtle and the porch and the prison. it is about the candle and the flag and the chef. write to [name].
- a short point
- a short point
- a short point
- now we know why

P5: THIS PART IS ABOUT A FEW THINGS. IT IS ABOUT THE TURTLE AND THE PORCH AND THE SHEPHERD. IT IS ABOUT THE CALCULATOR AND THE SKY AND THE WRITER. THIS IS *ONE PART*. THERE ARE TWO OF THEM AND 12 MORE AND FOUR MORE AND 40 AT MOST. WE FIND IT HERE. THAT IS THE WHOLE STORY.

P6: This part is about a few things. It is about the turtle and the taxi and the ticket. It is about the calculator and the snake and the elbow. This is *one part* and *a second part* and *a third part*.
- a short point
- a short point
- and that is the key point

P7: "this part is about a few things. it is about the turtle and the pelican and the iron. it is about the choir and the snake and the microphone. this is *one part* and *a second part* and *a third part*. this part is about a few more things. this part is about a few more things."

P8: This part is about a few things. It is about the ginger and the forehead and the cafe. It is about the friend and the grandfather and the basket. This is VERY CLEAR AND TRUE. This is *one part* and *a second part* and *a third part*. There are two of them and 12 more and four more.

P9: THIS PART IS ABOUT A FEW THINGS. IT IS ABOUT THE GINGER AND THE CARPENTER AND THE MUSEUM. IT IS ABOUT THE FRIEND AND THE STORM AND THE BASKET. WRITE TO [NAME] AT [PLACE]. THIS IS *ONE PART* AND *A SECOND PART* AND *A THIRD PART*.
- A SHORT POINT
- A SHORT POINT
- A SHORT POINT
- A SHORT POINT

P10: NEXT THIS PART IS ABOUT A FEW THINGS. IT IS ABOUT THE GINGER AND THE CARPENTER AND THE ROAD. IT IS ABOUT THE COAST AND THE LIME. THERE ARE TWO OF THEM AND 12 MORE.
- A SHORT POINT
- A SHORT POINT
- A SHORT POINT
- A SHORT POINT
```

| # | Rule | Pass |
|---|---|---|
| 1 | Use the exact word "marker" at least once. | yes |
| 2 | P2 has fewer than 7 sentences. | yes |
| 3 | Use the exact word "stove" at least once. | yes |
| 4 | P8 has fewer than 142 words. | yes |
| 5 | P1 has exactly 3 bullet points. Start each bullet point on a new line with "- ". | yes |
| 6 | Use the exact word "mug" at least once. | yes |
| 7 | P3 is wrapped in double quotation marks. | yes |
| 8 | Do not use the word "luck". | yes |
| 9 | P7 is written in all lowercase letters. | yes |
| 10 | P3 has no commas. | yes |
| 11 | P6 has exactly 3 bullet points. Start each bullet point on a new line with "- ". | yes |
| 12 | Do not use the word "cradle". | yes |
| 13 | P2 has no words with double letters, such as "book" or "apple". | yes |
| 14 | P6 ends with the exact phrase "and that is the key point". | yes |
| 15 | P9 has at least 3 highlighted parts in single asterisks, such as *this part*. | yes |
| 16 | P5 ends with the exact phrase "that is the whole story". | yes |
| 17 | P1 has no commas. | yes |
| 18 | P7 has at least 55 words. | yes |
| 19 | P5 is written in all capital letters. | yes |
| 20 | P10 has exactly 4 bullet points. Start each bullet point on a new line with "- ". | yes |
| 21 | P7 has fewer than 7 sentences. | yes |
| 22 | Use the exact word "turtle" at least 4 times. | yes |
| 23 | Use the exact word "ginger" at least 3 times. | yes |
| 24 | Use the exact word "necklace" at least once. | yes |
| 25 | P10 is written in all capital letters. | yes |
| 26 | Use the exact word "porch" at least 4 times. | yes |
| 27 | P4 has exactly 4 bullet points. Start each bullet point on a new line with "- ". | yes |
| 28 | Use the exact word "taxi" at least once. | yes |
| 29 | P4 ends with the exact phrase "now we know why". | yes |
| 30 | Use the exact word "pelican" at least once. | yes |
| 31 | P1 has at least 1 placeholders in square brackets, such as [name]. | yes |
| 32 | P10 starts with the word "next". | yes |
| 33 | P3 has at least 2 words in all capital letters. | yes |
| 34 | Do not use the word "soup". | yes |
| 35 | Use the exact word "forehead" at least once. | yes |
| 36 | Use the exact word "carpenter" at least 4 times. | yes |
| 37 | Do not use the word "trumpet". | yes |
| 38 | Do not use the word "tower". | yes |
| 39 | P9 is written in all capital letters. | yes |
| 40 | Use the exact word "voucher" at least once. | yes |
| 41 | Use the exact word "prison" at least once. | yes |
| 42 | P9 has exactly 4 bullet points. Start each bullet point on a new line with "- ". | yes |
| 43 | Use the exact word "shepherd" at least once. | yes |
| 44 | Use the exact word "ticket" at least once. | yes |
| 45 | P6 has at least 4 sentences. | yes |
| 46 | Use the exact word "iron" at least once. | yes |
| 47 | P7 has at least 3 highlighted parts in single asterisks, such as *this part*. | yes |
| 48 | Use the exact word "cafe" at least once. | yes |
| 49 | Use the exact word "museum" at least once. | yes |
| 50 | P4 is written in all lowercase letters. | yes |
| 51 | P5 has at least 1 highlighted parts in single asterisks, such as *this part*. | yes |
| 52 | Use the exact word "road" at least once. | yes |
| 53 | P8 has at least 3 numbers. Write numbers below 10 as words and numbers 10 and above as digits. | yes |
| 54 | P8 has at least 3 highlighted parts in single asterisks, such as *this part*. | yes |
| 55 | P3 has at least 2 numbers. Write numbers below 10 as words and numbers 10 and above as digits. | yes |
| 56 | P8 has at least 4 words in all capital letters. | yes |
| 57 | Use the exact word "candle" at least 4 times. | yes |
| 58 | Use the exact word "calculator" at least 2 times. | yes |
| 59 | P4 has at least 1 placeholders in square brackets, such as [name]. | yes |
| 60 | Use the exact word "choir" at least once. | yes |
| 61 | Do not use the word "kiosk". | yes |
| 62 | P5 has at least 4 numbers. Write numbers below 10 as words and numbers 10 and above as digits. | yes |
| 63 | P10 has no commas. | yes |
| 64 | Use the letter "j" fewer than 9 times. | yes |
| 65 | P2 is written in the second person. Use "you", and do not use "I", "me", "my", "we", "us" or "our". | yes |
| 66 | Use the exact word "friend" at least 2 times. | yes |
| 67 | Use the exact word "coast" at least 2 times. | yes |
| 68 | P5 is written in the first person. Use "I" or "we", and do not use "you". | yes |
| 69 | Use the exact word "lobster" at least once. | yes |
| 70 | Use the letter "x" fewer than 7 times. | yes |
| 71 | P2 has at least 4 numbers. Write numbers below 10 as words and numbers 10 and above as digits. | yes |
| 72 | P7 is wrapped in double quotation marks. | yes |
| 73 | P10 has at least 2 numbers. Write numbers below 10 as words and numbers 10 and above as digits. | yes |
| 74 | P1 has at least 5 words in all capital letters. | yes |
| 75 | Use the exact word "singer" at least once. | yes |
| 76 | P9 has no commas. | yes |
| 77 | Use the exact word "flag" at least once. | yes |
| 78 | Use the exact word "sky" at least once. | yes |
| 79 | Use the exact word "snake" at least 2 times. | yes |
| 80 | Do not use the word "plateau". | yes |
| 81 | P2 has fewer than 184 words. | yes |
| 82 | P6 has no commas. | yes |
| 83 | P4 has no commas. | yes |
| 84 | P9 has at least 2 placeholders in square brackets, such as [name]. | yes |
| 85 | Use the exact word "grandfather" at least once. | yes |
| 86 | Use the exact word "storm" at least once. | yes |
| 87 | Use the exact word "lime" at least once. | yes |
| 88 | P6 has at least 3 highlighted parts in single asterisks, such as *this part*. | yes |
| 89 | Use the exact word "chance" at least once. | yes |
| 90 | Use the exact word "harvest" at least once. | yes |
| 91 | Use the exact word "nutmeg" at least once. | yes |
| 92 | Use the exact word "chef" at least once. | yes |
| 93 | P3 has at least 3 highlighted parts in single asterisks, such as *this part*. | yes |
| 94 | Do not use the word "rainbow". | yes |
| 95 | P1 starts with the word "next". | yes |
| 96 | Use the exact word "writer" at least once. | yes |
| 97 | Use the exact word "elbow" at least once. | yes |
| 98 | Use the exact word "microphone" at least once. | yes |
| 99 | Use the exact word "basket" at least 2 times. | yes |
| 100 | P8 has no commas. | yes |
