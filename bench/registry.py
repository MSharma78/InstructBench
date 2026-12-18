# Task 002
# IFEVAL instruction types used

import sys

from config import IFEVAL_DIR

# lets python find google's ifeval code
sys.path.insert(0, str(IFEVAL_DIR))
from instruction_following_eval import instructions_registry

# all 25 ifeval instruction types (name -> checker)
ALL = instructions_registry.INSTRUCTION_DICT

# these control the whole answer, so we use them only alone (k=1)
SOLO_ONLY = [
    "detectable_format:constrained_response",
    "detectable_format:json_format",
    "combination:two_responses",
    "combination:repeat_prompt",
]

# the 21 types we can stack
STACKABLE = [name for name in ALL if name not in SOLO_ONLY]

def make(name, **settings):
    """Creates one instruction. Returns its text and its settings."""
    instruction = ALL[name](name)
    text = instruction.build_description(**settings)
    return text, instruction.get_instruction_args()
    