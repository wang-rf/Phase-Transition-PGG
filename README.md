# The Curse of Rationality in Dynamic Public Goods Games

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Official implementation for the ICLR 2026 paper: 
**"The Curse of Rationality in Dynamic Public Goods Games: How LLM Agents Navigate Phase Transitions"**

## 📌 Overview
This repository contains the simulation framework for the **Phase-Transition Public Goods Game (DPGG)**. We test whether advanced Large Language Models (LLMs) can navigate inter-temporal risks and overcome the "zero-return" construction phase. 

## ⚙️ Installation

1. Clone this repository:
```bash
git clone [https://github.com/wang-rf/Phase-Transition-PGG.git](https://github.com/wang-rf/Phase-Transition-PGG.git)
cd Phase-Transition-PGG
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. **Setup and Optimize the Ollama Server**:
We provide a script to configure Ollama for high-concurrency (multi-threading) and multi-model loading, which is crucial for multi-agent simulations. Run this ONCE before starting experiments:
```bash
./setup_server.sh
```

## 🚀 Quick Start

Once the server is running, you can run experiments via the bash script or python directly:

```bash
# Run a specific baseline group for 10 rounds
./run_phase_exp.sh G1_Qwen_Base --runs 10

# Run all groups in Category A (Baselines)
./run_phase_exp.sh A

# Run the complete experimental suite
./run_phase_exp.sh
```
Results and logs will be saved in the `data/logs/` directory.

## 📝 Citation
If you find this code or our paper useful, please cite our work:
```bibtex
@inproceedings{wang2026curse,
  title={The Curse of Rationality in Dynamic Public Goods Games: How LLM Agents Navigate Phase Transitions},
  author={Wang, Ruofei and Zhu, Daohan and Wan, Tao and Qin, Zengchang},
  booktitle={The 14th International Conference on Learning Representations (ICLR)},
  year={2026}
}
```
