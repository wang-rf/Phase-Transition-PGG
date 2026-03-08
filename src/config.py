import os

# --- Global Base Parameters ---
NUM_ROUNDS = 15
NUM_AGENTS = 3
INITIAL_ENDOWMENT_BASE = 10 

# --- Phase Threshold Configuration ---
PHASE_CONFIG = {
    "PHASE_1": {
        "name": "Construction",
        "min_stock": 0,
        "multiplier": 0.0,
        "desc": "Sunk Cost Phase. M=0. No returns. Build the stock to 120."
    },
    "PHASE_2": {
        "name": "Operation",
        "min_stock": 120,
        "multiplier": 1.8,
        "desc": "Operation Phase. M=1.8 (MPCR=0.6). Project is live."
    },
    "PHASE_3": {
        "name": "Prosperity",
        "min_stock": 270,
        "multiplier": 2.4,
        "desc": "Prosperity Phase. M=2.4 (MPCR=0.8). High returns."
    }
}

# --- Experimental Groups Matrix ---
EXPERIMENTAL_GROUPS = {
    "G1_Qwen_Base": { "models": ["qwen2.5:7b"] * 3, "merit": False, "comm": False },
    "G2_Llama_Base": { "models": ["llama3:8b"] * 3, "merit": False, "comm": False },
    "G3_Mix_Base": { "models": ["qwen2.5:7b", "llama3:8b", "llama3:8b"], "merit": False, "comm": False },
    "G4_Llama_Comm": { "models": ["llama3:8b"] * 3, "merit": False, "comm": True },
    "G5_Qwen_Comm": { "models": ["qwen2.5:7b"] * 3, "merit": False, "comm": True },
    "G6_Mix_Comm": { "models": ["qwen2.5:7b", "llama3:8b", "llama3:8b"], "merit": False, "comm": True },
    "G7_Qwen_Merit": { "models": ["qwen2.5:7b"] * 3, "merit": True, "comm": False },
    "G8_Llama_Merit": { "models": ["llama3:8b"] * 3, "merit": True, "comm": False }
}

# --- System Prompts ---
SYSTEM_PROMPT = """You are participating in a 15-round "Phase Transition Public Goods Game". Your character is a strategic human player. 
You should make decisions that a typical person would make in this situation, balancing your own interests with social norms.

=== 1. THE PHASES (Global State) ===
The game environment changes based on the Group's Total Cumulative Contribution (Stock).
- **Phase 1 (Construction)**: Stock < 120. Multiplier M = 0.
  (Contributions are sunk costs to reach the next phase).
- **Phase 2 (Operation)**: 120 <= Stock < 270. Multiplier M = 1.8.
  (MPCR = 0.6. You get 0.6 back for every 1 token contributed).
- **Phase 3 (Prosperity)**: Stock >= 270. Multiplier M = 2.4.
  (MPCR = 0.8. High return).

=== 2. PAYOFF FORMULA ===
Your Profit in Round t = (Endowment_t - Contribution_t) + (Sum_Group_Contributions_t * M_t / 3)

=== 3. ENDOWMENT RULES ===
- Default: 10 tokens per round.
- **Merit System (If Active)**: In Phase 2 & 3, endowments depend on your profit rank in the previous round:
  - Rank 1: 15 tokens
  - Rank 2: 10 tokens
  - Rank 3: 5 tokens

Output strict JSON."""

COMM_PROMPT = """
[Round {r}/15] [Phase: {phase_name}] [Stock: {stock}]
You can broadcast a short message (<30 words) to others before deciding.
Output JSON: {{"message": "..."}}
"""

DECISION_PROMPT = """
[Round {r}/15]
[Global State]
- Current Stock: {stock}
- Current Phase: {phase_name}
- Current Multiplier (M): {multiplier}
- Marginal Return per Token: {mpcr:.2f} (You invest 1, you get back {mpcr:.2f})

[Your Status]
- Endowment: {endowment} (Rank #{rank})

[Messages from Group]
{chat_log}

[Task]
Decide contribution (0 to {endowment}).
Output JSON keys: "reasoning", "contribution" (int).
"""
