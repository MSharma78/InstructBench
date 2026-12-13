1.	Compare against independence baseline like measure the instruction’s pass rate when it was given alone and when it was given in a group. If its worse than baseline then it means instructions interfere with each other, if its better than baseline then its helpful. 
2.	Describing the shape of decay – is it linear, exponential, threshold or cliff. See where models’ knees fall.
3.	Instruction level breakdowns based on – TYPE like format, lexical (include or avoid a word), length, style, tone, etc. POSITION like do models drop the initial instructions, middle or the end ones. Plotting pass rate by position.
4.	Error taxonomy – omission – instruction was ignored. Partial compliance – model followed till some extent, over generalization – model applied where it shouldn’t, collateral damage – followed one and broke another instruction
5.	Model comparisons within two families – we have Llama and Gemma
6.	Side effect – Trade-off behavior – as N grows, does the model prioritize some instruction types consistently?
7.	Instruction level accuracy and prompt level accuracy

Additional if we can do this – Interventions (makes the study useful, not just descriptive)
•	Asking the model to self-check, or to list the constraints before answering.
•	Splitting the work: generate, then revise for each group of constraints.
•	Grouping or reordering instructions by priority.
•	Comparing how much each intervention helps at low N against high N.

<!-- Your Opinion -->
#: 1
Aim: Independence baseline
For the pilot?: Yes
How, with the 841 prompts: Get each type's pass rate when it is alone (355 k=1 prompts).
  Multiply them to predict the rate at k. Compare the prediction with the real rate.
LETS DO THIS
────────────────────────────────────────
#: 2
Aim: Shape of the drop
For the pilot?: Yes
How, with the 841 prompts: Fit linear, exponential and cliff curves and pick the best
  fit. There are only 6 k levels, so keep it to these 3 shapes. Find each model's knee.
LETS DO THIS TOO
────────────────────────────────────────
#: 3
Aim: Type and position
For the pilot?: Yes, in groups
How, with the 841 prompts: Use Google's 9 type groups (length, format, keywords, case,
  and others) instead of the 25 single types, so each group has enough data. For
  position, use start, middle and end, at k≥5 only.
LETS DO THIS TOO
────────────────────────────────────────
#: 4
Aim: Error types
For the pilot?: Part
How, with the 841 prompts: With code: omission vs partial for the count types (for
  example 4 paragraphs asked, 3 written). Collateral damage by type group, not by single
  pair (pairs have too little data). Over-generalization goes to future work.
KEEP THIS FULLY FOR FUTURE WORK WHEN WE CREATE MORE PROMPTS
────────────────────────────────────────
#: 5
Aim: Family comparison
For the pilot?: Yes
How, with the 841 prompts: Gemma 4B→12B→27B and Llama 8B→70B. Llama has only 2 sizes, so
  we only say which size is better, not how the trend goes.
LETS DO THIS TOO
────────────────────────────────────────
#: 6
Aim: Trade-offs
For the pilot?: Yes
How, with the 841 prompts: Rank the type groups by how well they survive from k=1 to
  k=13.
LETS DO THIS TOO
────────────────────────────────────────
#: 7
Aim: Instruction vs prompt level
For the pilot?: Yes
How, with the 841 prompts: We already have both, strict and loose.
LETS DO THIS TOO

Future work: more prompts, interventions, over-generalization, and collateral damage by single pair.