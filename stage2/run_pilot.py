# Task 016
# 6 Steps = 1. Build the prompts (build_dataset.py) -> datasets/pilot.jsonl
# 2. Ask the models (generate.py, once per model with run: True in config.py) -> responses/
# 3. Score the answers (score.py) -> scores/per_instruction.jsonl
# 4. Fairness check (check.py): our prompts vs google's at k = 1 to 3
# 5. Analyze (analyze.py) -> results/
# 6. Draw the charts (figures.py) -> figures/

# runs the whole pilot with one command, in the right order. stops at the first step that fails.
#   python run_pilot.py                -> steps 3 to 6 only (free: no model calls, nothing is rebuilt)
#   python run_pilot.py --generate     -> also step 2: asks only the prompts with no answer yet (costs money)
#   python run_pilot.py --rebuild      -> also step 1: builds datasets/pilot.jsonl again (same seed = same prompts)
# 2 safety rules: asking the models costs money, so it never runs unless --generate is typed.
# and the prompt file is never written over unless --rebuild is typed.

import subprocess
import sys
import time
from pathlib import Path

from config import DATASETS_DIR, MODELS

# the same python that runs this file (the venv one), so every step uses the same packages
PYTHON = sys.executable
# every step runs inside stage2/, where the scripts and folders are
HERE = Path(__file__).parent


def run(name, *args):
    # runs 1 script, shows its output, and stops everything if it fails
    print(f"\n=== {name} {' '.join(args)} ===", flush=True)
    start = time.time()
    result = subprocess.run([PYTHON, name, *args], cwd=HERE)
    if result.returncode != 0:
        print(f"\nStopped: {name} failed (exit code {result.returncode}). The steps after it did not run.")
        sys.exit(result.returncode)
    print(f"--- {name} done in {time.time() - start:.0f} s", flush=True)


def main():
    generate = "--generate" in sys.argv
    rebuild = "--rebuild" in sys.argv

    # step 1: build the prompts (only with --rebuild, or when the file is missing)
    if rebuild or not (HERE / DATASETS_DIR / "pilot.jsonl").exists():
        run("build_dataset.py")
    else:
        print("Step 1 skipped: datasets/pilot.jsonl already exists (type --rebuild to build it again).")

    # step 2: ask the models (only with --generate). generate.py skips the prompts that already have an answer.
    if generate:
        for model in MODELS:
            if model["run"]:
                run("generate.py", model["name"])
    else:
        print("Step 2 skipped: no model calls (type --generate to ask the prompts that have no answer yet).")

    # steps 3 to 6: free, they only read files and write new ones
    run("score.py")
    run("check.py")
    run("analyze.py")
    run("figures.py")
    print("\nAll steps done.")


# runs main() only when i start this file, not when another file imports it
if __name__ == "__main__":
    main()


# Result: first test, free mode (python run_pilot.py), 5 open models
# step 1 and 2 skipped (prompt file exists, no --generate). steps 3 to 6 ran: score 19 s, check 0 s, analyze 26 s, figures 4 s.
# every file it wrote (scores/per_instruction.jsonl, 8 csv in results/, 8 png in figures/) came out exactly the same
# as the committed ones (git showed no change). so the one-command path gives the same results as running each file by hand.
