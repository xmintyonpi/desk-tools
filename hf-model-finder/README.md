# hf-model-finder

Scout models on the Hugging Face Hub from the terminal: search by term,
ranked by downloads, and inspect the actual GGUF file sizes of quantized
repos — handy when you are deciding what fits on which GPU.

```bash
python hfscan.py --search "llama 3.1" --top 10
python hfscan.py --search "qwen3" --gguf
python hfscan.py --repo "unsloth/Qwen3-4B-GGUF"
```
