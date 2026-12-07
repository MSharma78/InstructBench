# ADR-009 — Pilot uses 8 models: drop Qwen3 14B and 32B

- **Related:** TASK-010, ADR-006

## Context
The plan had 10 pilot models (8 open + 2 frontier). I want a smaller pilot: 6 open + 2 frontier.

## Decision
Drop **Qwen3 14B** and **Qwen3 32B**. Keep the Llama ladder (1B, 3B, 8B, 70B, Hermes-3 405B), Gemma 3 27B, GPT-5.1, and Claude Opus 4.8. Pilot grid: 8 models × 6 k-levels × 50 prompts ≈ 2,400 calls.

## Rationale
Qwen3 models are thinking models. In Stage 1, Qwen 3.5 27B gave 218 empty answers out of 541. The Llama ladder alone still covers the size question.

## Consequences
Only 1 cross-family model (Gemma 3 27B) in the pilot. Saves about $1–2. Qwen3 can come back at Mid/Full.
