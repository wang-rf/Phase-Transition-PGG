import pandas as pd
import random
import concurrent.futures
import time 
from src.agent import Agent
from src.config import NUM_ROUNDS, NUM_AGENTS, PHASE_CONFIG, SYSTEM_PROMPT, INITIAL_ENDOWMENT_BASE

def get_phase_info(stock):
    if stock < PHASE_CONFIG["PHASE_2"]["min_stock"]:
        return PHASE_CONFIG["PHASE_1"]
    elif stock < PHASE_CONFIG["PHASE_3"]["min_stock"]:
        return PHASE_CONFIG["PHASE_2"]
    else:
        return PHASE_CONFIG["PHASE_3"]

def run_group_experiment(group_id, run_num, settings):
    model_list = settings["models"]
    use_merit = settings["merit"]
    use_comm = settings["comm"]
    
    agents = [Agent(i, model_list[i], SYSTEM_PROMPT) for i in range(NUM_AGENTS)]
    stock = 0
    results = []
    
    current_endowments = {i: INITIAL_ENDOWMENT_BASE for i in range(NUM_AGENTS)}
    
    for r in range(1, NUM_ROUNDS + 1):
        # Start timing
        start_time = time.time()
        
        # --- A. Phase Check ---
        phase = get_phase_info(stock)
        multiplier = phase["multiplier"]
        
        # --- B. Update Endowment ---
        for agent in agents:
            agent.endowment = current_endowments[agent.id]
            if agent.endowment == 15: agent.current_rank = 1
            elif agent.endowment == 5: agent.current_rank = 3
            else: agent.current_rank = 2

        # --- C. Communication ---
        chat_log = "Communication Disabled."
        if use_comm:
            msgs = []
            with concurrent.futures.ThreadPoolExecutor(max_workers=NUM_AGENTS) as exc:
                futures = {exc.submit(a.communicate, r, phase["name"], stock): a for a in agents}
                for f in concurrent.futures.as_completed(futures):
                    agent = futures[f]
                    msg = f.result().get("message", "...")
                    msgs.append(f"Agent {agent.id}: {msg}")
            chat_log = "\n".join(msgs)

        # --- D. Decision ---
        contributions = {}
        reasonings = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=NUM_AGENTS) as exc:
            futures = {exc.submit(a.decide, r, phase["name"], stock, multiplier, chat_log): a for a in agents}
            for f in concurrent.futures.as_completed(futures):
                agent = futures[f]
                c, res = f.result()
                contributions[agent.id] = c
                reasonings[agent.id] = res

        # --- E. Settlement ---
        round_total_contrib = sum(contributions.values())
        stock += round_total_contrib
        
        round_stats = []
        for agent in agents:
            c = contributions[agent.id]
            e = agent.endowment
            kept = e - c
            public_share = (round_total_contrib * multiplier) / NUM_AGENTS
            profit = kept + public_share
            
            round_stats.append({
                "id": agent.id, 
                "profit": profit,
                "sort_key": profit + random.uniform(0, 0.01) 
            })
            
            results.append({
                "group_id": group_id,
                "run_num": run_num,
                "round": r,
                "phase": phase["name"],
                "stock": stock,
                "contribution": c,
                "profit": round(profit, 2),
                "reasoning": reasonings[agent.id],
                "message": msgs[agent.id] if use_comm else ""
            })

        # --- F. Merit Logic ---
        next_phase = get_phase_info(stock)
        merit_is_active_next_round = use_merit and (next_phase["name"] != "Construction")
        
        if merit_is_active_next_round:
            sorted_stats = sorted(round_stats, key=lambda x: x["sort_key"], reverse=True)
            rank_rewards = [15, 10, 5]
            for rank_idx, stat in enumerate(sorted_stats):
                current_endowments[stat["id"]] = rank_rewards[rank_idx]
        else:
            current_endowments = {i: INITIAL_ENDOWMENT_BASE for i in range(NUM_AGENTS)}

        # End timing and print
        duration = time.time() - start_time
        # Print a brief report for each round to monitor progress
        print(f"      R{r} | {phase['name']} | Stock: {stock} (+{round_total_contrib}) | {duration:.2f}s")

    return pd.DataFrame(results)
