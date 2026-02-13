#!/bin/bash
# Download pre-trained model weights
set -e

MODEL_DIR="models/weights"
mkdir -p "$MODEL_DIR"

echo "=== Model Download Script ==="
echo "This script helps download the required AI model weights."
echo ""

# Check for huggingface-cli
if ! command -v huggingface-cli &> /dev/null; then
    echo "Installing huggingface_hub..."
    pip install huggingface_hub
fi

echo ""
echo "Note: Some models require authentication."
echo "Run 'huggingface-cli login' first if you have a HuggingFace token."
echo ""

# SAM2 weights
echo "[1/3] Downloading SAM2 model weights..."
if [ ! -f "$MODEL_DIR/sam2_hiera_large.pt" ]; then
    echo "  Download SAM2 weights from: https://github.com/facebookresearch/sam2"
    echo "  Place sam2_hiera_large.pt in $MODEL_DIR/"
else
    echo "  SAM2 weights already present"
fi

# LLaMA (GGUF format for llama.cpp)
echo ""
echo "[2/3] LLaMA model (GGUF format)..."
if [ ! -f "$MODEL_DIR/llama-3.2-8b-medical.gguf" ]; then
    echo "  Download a medical LLaMA GGUF model and place it at:"
    echo "  $MODEL_DIR/llama-3.2-8b-medical.gguf"
    echo ""
    echo "  Recommended sources:"
    echo "  - HuggingFace: search for 'llama-3.2 medical gguf'"
    echo "  - Convert from HF format using llama.cpp/convert.py"
else
    echo "  LLaMA weights already present"
fi

# Qwen (will be auto-downloaded by HuggingFace Transformers)
echo ""
echo "[3/3] Qwen2.5-VL model..."
echo "  Qwen models are auto-downloaded on first use via HuggingFace Transformers."
echo "  Ensure you have set HF_TOKEN in your .env file for gated models."
echo "  Model ID: Qwen/Qwen2.5-VL-7B-Instruct"

echo ""
echo "=== Download guidance complete ==="
echo "Models that are not pre-downloaded will use fallback/template modes."
