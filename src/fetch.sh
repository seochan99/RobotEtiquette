#!/bin/bash
# download pre-quantised community builds first, then the shared-base trio from the official repositories
export HF_HUB_DISABLE_TELEMETRY=1
for r in Llama:mlx-community/Meta-Llama-3.1-8B-Instruct-4bit Qwen3:mlx-community/Qwen3-8B-4bit Olmo:mlx-community/Olmo-3-7B-Instruct-4bit Granite:mlx-community/granite-4.1-8b-4bit Ministral:mlx-community/Ministral-3-8B-Instruct-2512-4bit Qwen35:mlx-community/Qwen3.5-9B-4bit Gemma:mlx-community/gemma-4-12B-it-4bit; do
 id=${r#*:}; uv run hf download $id --local-dir models/$(basename $id) --quiet >/dev/null 2>>models/err.log && echo "done $id"; done
