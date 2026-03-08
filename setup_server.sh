#!/bin/bash

# ==========================================
# 1. Server Setup Script (Run ONCE)
# ==========================================

echo "🛑 [Phase 1] Cleaning up OLD services..."

# 1. Stop old services
if systemctl is-active --quiet ollama; then
    sudo systemctl stop ollama
fi
pkill -9 ollama
# Confirm port release
fuser -k 11434/tcp 2>/dev/null
sleep 2

# ---------------------------------------------------------

echo "🚀 [Phase 2] Starting Optimized Ollama (RTX 5090 Mode)..."

# 2. Set high concurrency parameters
export OLLAMA_HOST=0.0.0.0:11434
export OLLAMA_NUM_PARALLEL=8       # Key: Allow 8 concurrent requests
export OLLAMA_MAX_LOADED_MODELS=2  # Key: Allow loading two models simultaneously
export OLLAMA_KEEP_ALIVE=24h       # Key: Keep models in memory

# 3. Start in background
nohup ollama serve > ollama.log 2>&1 &
echo "   Ollama Server started in background."

# 4. Wait for service readiness
echo "   Waiting for API..."
for i in {1..20}; do
    if curl -s http://localhost:11434/api/tags >/dev/null; then
        echo "✅ Server is UP and Ready!"
        break
    fi
    sleep 1
done

# ---------------------------------------------------------

echo "📦 [Phase 3] Pre-loading Models..."
# This will only verify, not re-download if already exists
ollama pull qwen2.5:7b
ollama pull llama3:8b

echo "🎉 Server Setup Complete! You can now run experiments repeatedly."
