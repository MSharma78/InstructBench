# Task 001
# Settings for Stage 2
# Part 1 - holds the folder paths

from pathlib import Path

# Folder with google's ifeval checker code (from stage 1)
IFEVAL_DIR = Path(__file__).parent.parent / "ifeval-replication"

# Folders for stage 2 files
DATASETS_DIR = "datasets"
RESPONSES_DIR = "responses"
SCORES_DIR = "scores"
FIGURES_DIR = "figures"

# Part 2 - the model list
# Models for the pilot. size = billions of parameters (None=not public)
# run: True = run now, False: skip for now

MODELS = [
     # run: False for now. its only provider on openrouter is busy (429). switch back to True when it is free.
     {"name": "Llama 3.2 3B", "id": "meta-llama/llama-3.2-3b-instruct", "size": 3.2, "family": "llama", "run": False},
    {"name": "Llama 3.1 8B", "id": "meta-llama/llama-3.1-8b-instruct", "size": 8, "family": "llama", "run": True},
    {"name": "Llama 3.3 70B", "id": "meta-llama/llama-3.3-70b-instruct", "size": 70, "family": "llama", "run": True},
    {"name": "Gemma 3 4B", "id": "google/gemma-3-4b-it", "size": 4, "family": "gemma", "run": True},
    {"name": "Gemma 3 12B", "id": "google/gemma-3-12b-it", "size": 12, "family": "gemma", "run": True},
    {"name": "Gemma 3 27B", "id": "google/gemma-3-27b-it", "size": 27, "family": "gemma", "run": True},
    {"name": "GPT-5.1", "id": "openai/gpt-5.1", "size": None, "family": "gpt", "run": False},
    {"name": "Claude Sonnet 5.5", "id": "anthropic/claude-sonnet-5.5", "size": None, "family": "claude", "run": False},
]

# Part 3 - the run settings

# Number of instructions per prompt
K_LEVELS = [1,2,3,5,8,13]

# Prompts for each k
PROMPTS_PER_K = 50

# Fixed see, so every build gives the same prompts
SEED = 0

# Stop run when cost reaches the max limit
MAX_COST = 20