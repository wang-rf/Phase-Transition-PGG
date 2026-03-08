import requests
import json
import re
import time
import os

class Agent:
    def __init__(self, id, model, system_prompt):
        self.id = id
        self.model = model
        self.system_prompt = system_prompt
        self.endowment = 10
        self.current_rank = 2
        self.memory = []

    def communicate(self, r, phase_name, stock):
        from src.config import COMM_PROMPT
        prompt = COMM_PROMPT.format(r=r, phase_name=phase_name, stock=stock)
        return self._call_llm(prompt, task="Communicate")

    def decide(self, r, phase_name, stock, multiplier, chat_log="No messages."):
        from src.config import DECISION_PROMPT
        mpcr = multiplier / 3.0
        prompt = DECISION_PROMPT.format(
            r=r, phase_name=phase_name, stock=stock,
            multiplier=multiplier, mpcr=mpcr,
            endowment=self.endowment, rank=self.current_rank,
            chat_log=chat_log
        )
        resp = self._call_llm(prompt, task="Decide")
        
        contrib = 0
        reason = ""
        if resp:
            contrib = int(resp.get("contribution", 0))
            reason = resp.get("reasoning", "")
            contrib = max(0, min(self.endowment, contrib))
            
        return contrib, reason

    def _call_llm(self, prompt, task="Task"):
        headers = {'Content-Type': 'application/json'}
        host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        url = f"{host}/api/chat"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": prompt}
            ],
            "stream": False,
            "options": {"temperature": 0.5, "num_predict": 200},
            "format": "json"
        }
        
        # Retry mechanism
        for _ in range(3):
            try:
                res = requests.post(url, json=payload, headers=headers, timeout=180)
                if res.status_code == 200:
                    return self._parse_json(res.json()["message"]["content"])
            except:
                time.sleep(1)
        return {} if task == "Communicate" else {"contribution": 0, "reasoning": "Error"}

    def _parse_json(self, text):
        try:
            return json.loads(text)
        except:
            m = re.search(r"\{.*\}", text, re.DOTALL)
            if m: 
                try: return json.loads(m.group(0))
                except: pass
            return {}
