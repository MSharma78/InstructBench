# ADR-006 — Within-family dense ladder as primary size axis

- **Related:** TASK-012, TASK-015

## Context
Cross-family model comparisons confound size with training data, recipe, and tokenizer. A clean size effect needs architecture/training held roughly constant.

## Decision
Anchor the size axis with a **within-family dense ladder** — Llama 3.x: 8B, 70B, plus a second ladder in Gemma 3: 4B, 12B, 27B.

## Rationale
The within-family line isolates parameter count as the variable; cross-family points show generality. Reviewers expect this control.

## Consequences
MoE models (total vs active params) deferred to Mid/Full.
Llama 3.2 3B was removed from the pilot: its only OpenRouter provider stayed busy (429). The Llama line has 2 points (8B, 70B).
