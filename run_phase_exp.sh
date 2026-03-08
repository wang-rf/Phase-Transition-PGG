#!/bin/bash

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags >/dev/null; then
    echo "⚠️  Ollama is NOT running. Please start the Ollama server first."
    exit 1
fi

echo "🧪 Starting Phase Transition Experiments..."

# --- Usage Instructions ---
# 1. Run all groups (Default): ./run_phase_exp.sh
# 2. Run specific category:    ./run_phase_exp.sh A
# 3. Run specific group:       ./run_phase_exp.sh G1_Qwen_Base
# 4. Mix runs:                 ./run_phase_exp.sh A G4_Llama_Comm
# 5. Custom run counts:        ./run_phase_exp.sh A --runs 50

# Pass all arguments ($@) directly to main.py
# If no arguments are provided, main.py will run all groups by default
python -u main.py --runs 30 "$@"

echo "DONE."
