import argparse
import pandas as pd
import os
import sys
from src.config import EXPERIMENTAL_GROUPS
from src.game_engine import run_group_experiment

sys.stdout.reconfigure(line_buffering=True)

# Define category mapping for batch execution
CATEGORY_MAP = {
    "A": ["G1_Qwen_Base", "G2_Llama_Base", "G3_Mix_Base"],
    "B": ["G4_Llama_Comm", "G5_Qwen_Comm", "G6_Mix_Comm"],
    "C": ["G7_Qwen_Merit", "G8_Llama_Merit"]
}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=10, help="Number of runs per group")
    parser.add_argument("--groups", nargs='+', default=[], help="Specific groups (e.g. G1_Qwen_Base) or Categories (A, B, C)")
    args = parser.parse_args()
    
    os.makedirs("data/logs", exist_ok=True)
    
    # Parse target groups
    target_groups = []
    
    # Run all groups by default if no arguments are provided
    if not args.groups:
        target_groups = list(EXPERIMENTAL_GROUPS.keys())
    else:
        for item in args.groups:
            if item in CATEGORY_MAP:
                # Expand category (A, B, C) into corresponding groups
                target_groups.extend(CATEGORY_MAP[item])
            elif item in EXPERIMENTAL_GROUPS:
                # If a specific group name is provided
                target_groups.append(item)
            else:
                print(f"⚠️ Warning: Unknown group or category '{item}', skipping.")
    
    # Remove duplicates and sort
    target_groups = sorted(list(set(target_groups)))
    
    if not target_groups:
        print("❌ No valid groups selected. Exiting.")
        return

    print(f"🚀 Starting Experiments. Rounds per Group: {args.runs}")
    print(f"📋 Target Groups: {target_groups}")
    
    for group_id in target_groups:
        settings = EXPERIMENTAL_GROUPS[group_id]
        print(f"\n▶️  Running Group: {group_id}")
        print(f"    Models: {settings['models']}")
        print(f"    Merit: {settings['merit']} | Comm: {settings['comm']}")
        
        all_results = []
        output_file = f"data/logs/Exp_{group_id}.csv"
        
        for i in range(1, args.runs + 1):
            print(f"    Run {i}/{args.runs}...", end="\r")
            try:
                df = run_group_experiment(group_id, i, settings)
                all_results.append(df)
                pd.concat(all_results).to_csv(output_file, index=False)
            except Exception as e:
                print(f"\n    ❌ Error in Run {i}: {e}")
                import traceback
                traceback.print_exc()
        
        print(f"\n    ✅ Group {group_id} Completed.")

    print("\n🎉 All Experiments Finished.")

if __name__ == "__main__":
    main()
