# Task 003
# Which instructions cannot go together
# reuses the IFEVAL import that is already in registry.py
from registry import instructions_registry 

# google's clash list. conflict_make adds the other direction (if a clashes with b, b clashes with a)
# set(others) - make copy so google's original list stays unchanged
# conflict_make makes every instruction  clash with itself. So clashes(a, a) is True, and the same instruction type cannot appear twice in one prompt
CLASHES = instructions_registry.conflict_make(
    {name: set(others) for name, others in instructions_registry.INSTRUCTION_CONFLICTS.items()}
)

# 2 clashes google's list misses
EXTRA = [
    ("startend:end_checker", "detectable_content:postscript"),
    ("change_case:english_lowercase", "detectable_format:multiple_sections"),
]
# for loop adds my 2 extra clashes in both directions
for a, b in EXTRA:
    CLASHES[a].add(b)
    CLASHES[b].add(a)

def clashes(a, b):
    """True if instructions a and b cannot go together."""
    return b in CLASHES[a]

