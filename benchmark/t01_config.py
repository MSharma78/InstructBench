# T01
# Settings for the benchmark

from pathlib import Path

# Part 1 - folder paths
# HERE is the benchmark/ folder, so the paths work from any folder
HERE = Path(__file__).parent

DATASETS_DIR = HERE / "datasets"
RESPONSES_DIR = HERE / "responses"
SCORES_DIR = HERE / "scores"
RESULTS_DIR = HERE / "results"
FIGURES_DIR = HERE / "figures"

# Part 2 - the 6 models
# Nemotron 3 Nano (nvidia/nemotron-3-nano-30b-a3b) was dropped in T23: OpenRouter no longer serves it
# total = total size, active = size used for each word (billions of parameters)
# T03 checks these sizes and if thinking can be turned off

MODELS = [
    {"name": "Qwen 3.5 9B", "id": "qwen/qwen3.5-9b", "family": "qwen", "total": 9, "active": 9},
    {"name": "Qwen 3.5 27B", "id": "qwen/qwen3.5-27b", "family": "qwen", "total": 27, "active": 27},
    {"name": "Qwen 3.5 122B", "id": "qwen/qwen3.5-122b-a10b", "family": "qwen", "total": 122, "active": 10},
    {"name": "Qwen 3.5 397B", "id": "qwen/qwen3.5-397b-a17b", "family": "qwen", "total": 397, "active": 17},
    {"name": "Nemotron 3 Super", "id": "nvidia/nemotron-3-super-120b-a12b", "family": "nemotron", "total": 120, "active": 12},
    {"name": "Nemotron 3 Ultra", "id": "nvidia/nemotron-3-ultra-550b-a55b", "family": "nemotron", "total": 550, "active": 55},
]

# the 3 closed models (T24 and T25). OpenAI does not publish their sizes
GPT_MODELS = [
    {"name": "GPT-6.2 Sol", "id": "openai/gpt-6.2-sol", "family": "gpt"},
    {"name": "GPT-6 Luna", "id": "openai/gpt-6-luna", "family": "gpt"},
    {"name": "GPT-6.3 Astra", "id": "openai/gpt-6.3-astra", "family": "gpt"},
]

# Part 3 - run settings

# Fixed seed, so every build gives the same 300 prompts
SEED = 0

# Most tokens one answer can use. T07 and T21 check if this is enough
MAX_TOKENS = 8192

# token limit for the 3 GPT models (T24): they think by default, and thinking uses part of the limit
GPT_MAX_TOKENS = 16384

# 0 = the model picks its most likely answer every time
TEMPERATURE = 0

# Thinking off. T03 tested this on all 7 models: thinking tokens dropped to 0 for every model
REASONING = {"enabled": False}

# The run stops when the cost reaches this limit (dollars)
MAX_COST = 50
