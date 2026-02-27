# Add a Hugging Face GGUF model to Ollama

This guide uses an NVIDIA GPU profile and a GGUF model sized for ~12 GB VRAM.

## Selected model (12 GB NVIDIA GPU)

- Repo: https://huggingface.co/lmstudio-community/Meta-Llama-3.1-8B-Instruct-GGUF
- File: `Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf` (~4.9 GB)
- Why: 8B Q4_K_M balances quality and VRAM for 12 GB cards.

If you run into VRAM pressure, use `Meta-Llama-3.1-8B-Instruct-Q3_K_L.gguf` instead.

## Steps

1. Copy the env file and keep Ollama pointing at the container:

   ```bash
   cp .env.example .env
   ```

   Confirm `OLLAMA_HOST=ollama:11434` in `.env`.

2. Download the GGUF into the shared mount:

   ```powershell
   Invoke-WebRequest `
     -Uri "https://huggingface.co/lmstudio-community/Meta-Llama-3.1-8B-Instruct-GGUF/resolve/main/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf" `
     -OutFile "shared/models/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf"
   ```

3. Start the stack using the NVIDIA GPU profile:

   ```bash
   docker compose --profile gpu-nvidia up -d
   ```

4. Import the model into Ollama:

   ```bash
   docker compose --profile gpu-nvidia exec -T ollama ollama create llama3.1-8b-instruct -f /data/ollama/Modelfile.llama3.1-8b-instruct
   ```

5. Verify the model is registered:

   ```bash
   docker compose --profile gpu-nvidia exec -T ollama ollama list
   ```

You can now select `llama3.1-8b-instruct` in n8n's Ollama credentials.
