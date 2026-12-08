# TODO — IFEval-Stack

Two-queue task system: BACKLOG (agent work) + INBOX (human decisions).

---

## Agent Queue (TASK-NNN)

| ID | Title | Status | Epic | Blocked By |
|---|---|---|---|---|
| TASK-001 | Setup | open | EPIC-01 | (none) |
| TASK-002 | Instruction list (registry.py) | blocked | EPIC-01 | TASK-001 |
| TASK-003 | Clash list (conflict.py) | blocked | EPIC-01 | TASK-001 |
| TASK-004 | Topic list (topics.py) | open | EPIC-01 | (none) |
| TASK-005 | Prompt builder (compose.py) | blocked | EPIC-01 | TASK-002, TASK-003, TASK-004 |
| TASK-006 | Build the dataset (build_dataset.py) | blocked | EPIC-01 | TASK-005 |
| TASK-007 | Test the prompts | blocked | EPIC-01 | TASK-006 |
| TASK-008 | New generate.py | blocked | EPIC-02 | TASK-006 |
| TASK-009 | New score.py | blocked | EPIC-02 | TASK-006 |
| TASK-010 | Check models and prices | open | EPIC-02 | (none) |
| TASK-011 | Small test run | blocked | EPIC-02 | TASK-007, TASK-008, TASK-009, TASK-010 |
| TASK-012 | Full pilot run (6 open models) | blocked | EPIC-02 | TASK-011 |
| TASK-013 | Score and check | blocked | EPIC-02 | TASK-012 |
| TASK-014 | Analyze (analyze.py) | blocked | EPIC-03 | TASK-013 |
| TASK-015 | Charts (figures.py) | blocked | EPIC-03 | TASK-014 |
| TASK-016 | One command (run_pilot.py) | blocked | EPIC-03 | TASK-015 |
| TASK-017 | Report | blocked | EPIC-03 | TASK-016 |

## Human Queue (IN-NNN)

No open questions. IN-001, IN-002, and IN-003 are resolved.
