# Local Setup Guide (SOC 2 - Secure Configuration)

Follow these steps on your machine before running any containers.

## 1) Create local `.env`
- Copy the template: `cp .env.example .env`
- **Do not commit** the `.env` file.

## 2) Set strong secrets
- Replace the placeholder values in `.env` with strong secrets:
  - `POSTGRES_PASSWORD`
  - `N8N_ENCRYPTION_KEY`
  - `N8N_USER_MANAGEMENT_JWT_SECRET`
- Use a password manager or a secure generator to create them.

## 3) Choose your Ollama host
- Default (inside Docker): keep `OLLAMA_HOST=ollama:11434`
- If running Ollama locally on macOS: set `OLLAMA_HOST=host.docker.internal:11434`

## 4) Start the stack
- CPU-only: `docker compose --profile cpu up`
- NVIDIA GPU: `docker compose --profile gpu-nvidia up`
- AMD GPU (Linux): `docker compose --profile gpu-amd up`

## 5) Confirm access
- n8n: <http://localhost:5678/>
- Qdrant: <http://localhost:6333/>
- Ollama: <http://localhost:11434/>

## 6) Security reminder
- Keep `.env` local-only.
- If you expose services externally, add TLS termination and access controls.
