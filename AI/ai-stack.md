# AI Stack Setup Guide

A guide to setting up a local AI stack using **Ollama**, **LiteLLM**, **OpenCode**, and **OCX**.

---

## Overview

| Tool | Description |
|------|-------------|
| **Ollama** | Run LLMs locally on your machine. Supports downloading, managing, and serving open-source models (Llama, Gemma, Mistral, etc.) via a simple CLI and REST API. |
| **LiteLLM** | A lightweight LLM gateway/proxy that unifies 100+ LLM APIs (OpenAI, Anthropic, Ollama, Azure, Bedrock, etc.) under a single OpenAI-compatible API. Provides load balancing, fallbacks, rate limiting, virtual keys, and logging. |
| **OpenCode** | An AI coding agent that runs in your terminal. It connects to any LLM provider (via LiteLLM or direct API) and acts as an autonomous coding agent in your terminal. |
| **OCX** | A profile manager for OpenCode. Lets you create, share, and switch between isolated OpenCode configurations (profiles) with different models, plugins, MCP servers, and settings—ideal for multi-project or multi-team setups. |

---

## Prerequisites

- API keys from your AI provider(s) (OpenAI, Anthropic, etc.)
- Linux/macOS/WSL (Windows via WSL recommended)
- Docker & Docker Compose (for LiteLLM)
- `curl`, `systemd` (Linux), Docker Compose

---

## 1. Ollama (Optional — Local Models)

Run open-source LLMs locally on your machine.

### Installation

**Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows (PowerShell):**
```powershell
irm https://ollama.com/install.ps1 | iex
```

> **Note:** Ollama can also be run via Docker. See [ollama.com](https://ollama.com/) and [docs.ollama.com](https://docs.ollama.com/) for details.

### Download & Run Models

```bash
# Run (auto-downloads if not present)
ollama run gemma3:4b

# Download only (without running)
ollama pull gemma3:4b
```

**Cloud models (Ollama Cloud):**
```bash
ollama signin          # Login first (required for cloud models)
ollama run gemma3:4b:cloud   # Runs the model (auto-downloads if not present)
```
> **Note:** `ollama run` automatically downloads the model if it's not already present. Use `ollama pull` only if you want to download *without* running.

**Hugging Face models (GGUF):**
```bash
ollama run hf.co/unsloth/gemma-3-4b-it-GGUF
```

**Custom models via Modelfile:**
```bash
# Modelfile
FROM ./path/to/model.gguf

ollama create my-model -f Modelfile
ollama run my-model
```

**Model storage locations:**
- Linux (system): `/usr/share/ollama/.ollama/models`
- Linux (user): `~/.ollama/models`
- Windows: `C:\Users\<YourName>\.ollama\models`

---

### Expose Ollama on LAN (Linux)

By default Ollama binds to `127.0.0.1`. To expose on LAN:

```bash
sudo systemctl edit ollama
```

Add under `[Service]`:
```ini
[Service]
Environment="OLLAMA_HOST=0.0.0.0:11434"
```

Then:
```bash
sudo systemctl daemon-reload
sudo systemctl restart ollama
ss -antp | grep 11434  # Should show 0.0.0.0:11434
```

> **Windows:** Search for "Ollama expose LAN Windows" — typically involves editing the service or using `netsh`.

---

## 2. LiteLLM Gateway (Optional — Unified LLM Gateway)

Unifies 100+ LLM providers behind one OpenAI-compatible API. Adds load balancing, fallbacks, virtual keys, budgets, logging, and an admin UI.

### Quick Start (Docker Compose)

```bash
# Get compose files
curl -O https://raw.githubusercontent.com/BerriAI/litellm/main/docker-compose.yml
curl -O https://raw.githubusercontent.com/BerriAI/litellm/main/prometheus.yml

# Create .env with required keys
echo 'LITELLM_MASTER_KEY="sk-1234"' > .env
echo 'LITELLM_SALT_KEY="sk-1234"' >> .env  # Generate a secure random key!
```

> **Generate a secure salt key:** <https://1password.com/password-generator/>

```bash
docker compose up -d
```

Access:
- **Admin UI:** <http://localhost:4000/ui> (login: `admin` / `LITELLM_MASTER_KEY`)
- **API Base:** `http://localhost:4000/v1`

> **Alternative:** Clone the repo and edit `.env` directly: `git clone https://github.com/BerriAI/litellm`

### Configure Models in Admin UI

1. Open Admin UI → **Models + Endpoints** → **Add Model**
2. Set **Provider**, **Model Name**, **API Key**
3. (Optional) Set **Custom Model Name** → `provider/model` and **Public Model Name** for client-facing alias
4. Test connection → Save

### Virtual Keys (Client Access)

1. Admin UI → **Virtual Keys** → **Create Key**
2. Select allowed models, set RPM/TPM limits, budgets, policies
3. **Save the key immediately** — shown only once

### Router Settings

- Admin UI → **Settings / Router Settings** → **General** → Set `max_parallel_requests`

### Expose LiteLLM on LAN

Same approach as Ollama: bind to `0.0.0.0:4000` via Docker Compose `ports:` or reverse proxy (nginx/Caddy/Traefik).

---

## 3. OpenCode (AI Coding Agent)

Terminal-based AI coding agent. Works with any LLM via direct API or LiteLLM gateway.

### Installation

```bash
curl -fsSL https://opencode.ai/install | bash
```

**Windows:** Use [WSL](https://opencode.ai/docs/windows-wsl) or `npm install -g opencode-ai`.

### Quick Start

```bash
cd your-project
opencode
```

Inside OpenCode:
```
/connect    # Select provider (LiteLLM appears if running)
/model      # Pick a model
```

> **API keys** stored at `~/.local/share/opencode/auth.json` (Linux/macOS).

### With LiteLLM

Only the LiteLLM virtual key is needed — all models route through the gateway.

---

## 4. OCX (OpenCode Profiles)

Profile manager for OpenCode. Create isolated, shareable configurations (models, plugins, MCPs, agents) per project or team.

### Installation

**Linux/macOS:**
```bash
curl -fsSL https://ocx.kdco.dev/install.sh | sh
```

**Any platform (npm):**
```bash
npm install -g ocx
```

### Initialize

```bash
ocx init --global
```

### Install Community Profiles

```bash
# KDCO workspace profile (free models via LiteLLM)
ocx profile add ws --source tweak/p-1vp4xoqv --from https://tweakoc.com/r --global

# OMO profile (Oh-My-Opencode plugins)
ocx profile add omo --source kit/omo --from https://ocx-kit.kdco.dev --global
```

### Create a Custom Profile (e.g., `oms` for Oh-My-Opencode-Slim)

```bash
ocx profile add oms --global
```

Creates 3 files at `~/.config/opencode/profiles/oms/`:
- `ocx.jsonc`
- `opencode.jsonc`
- `AGENTS.md`

---

### Example: `opencode.jsonc` (LiteLLM Gateway Config)

```json
{
  "$schema": "https://opencode.ai/config.json",

  "provider": {
    "litellm": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "LiteLLM",
      "options": {
        "baseURL": "http://<YOUR_LAN_IP>:4000/v1"
      },
      "models": {
        "nvidia_nim/moonshotai/kimi-k2.6": {
          "name": "Kimi-k2.6 (LiteLLM Nvidia NIM)"
        },
        "ollama-local/minimax-m2.5:cloud": {
          "name": "minimax-m2.5 (LiteLLM Ollama-local Cloud)"
        }
      }
    }
  },

  "model": "litellm/nvidia_nim/moonshotai/kimi-k2.6",

  "plugin": [
    "oh-my-opencode-slim@latest"
  ],

  "experimental": {
    "background_subagents": true
  }
}
```

> Replace `<YOUR_LAN_IP>` with your LiteLLM server's LAN IP (or `localhost` if local).

---

### Example: `oh-my-opencode-slim.jsonc` (Agent Model Assignments)

```json
{
  "$schema": "https://unpkg.com/oh-my-opencode-slim@latest/oh-my-opencode-slim.schema.json",

  "backgroundJobs": {
    "maxSessionsPerAgent": 3
  },

  "preset": "litellm-preset",

  "presets": {
    "litellm-preset": {
      "orchestrator": {
        "model": "litellm/ollama-local/minimax-m2.5:cloud",
        "skills": ["*"],
        "mcps": ["*", "!context7"]
      },
      "oracle": {
        "model": "litellm/nvidia_nim/moonshotai/kimi-k2.6",
        "variant": "max",
        "skills": ["simplify"],
        "mcps": []
      },
      "council": {
        "model": "litellm/nvidia_nim/moonshotai/kimi-k2.6",
        "variant": "high",
        "skills": [],
        "mcps": []
      },
      "librarian": {
        "model": "litellm/nvidia_nim/moonshotai/kimi-k2.6",
        "skills": [],
        "mcps": ["websearch", "context7", "gh_grep"]
      },
      "explorer": {
        "model": "litellm/nvidia_nim/moonshotai/kimi-k2.6",
        "skills": [],
        "mcps": []
      },
      "designer": {
        "model": "litellm/nvidia_nim/moonshotai/kimi-k2.6",
        "variant": "medium",
        "skills": [],
        "mcps": []
      },
      "fixer": {
        "model": "litellm/nvidia_nim/moonshotai/kimi-k2.6",
        "variant": "high",
        "skills": [],
        "mcps": []
      }
    }
  }
}
```

> See [oh-my-opencode-slim docs](https://github.com/alvinunreal/oh-my-opencode-slim/tree/master/docs) for schema details.

---

### Authenticate & Run Profile

```bash
# One-time interactive auth (select provider, enter API key)
ocx oc -p oms -- opencode auth login

# Refresh model list from gateway
ocx oc -p oms -- opencode models --refresh

# Launch the profile
ocx oc -p oms
```

### Profile Management

```bash
ocx profile list --global
ocx profile show oms --global
```

API keys stored at `~/.local/share/opencode/auth.json`.

---

## Architecture Overview

> **Note:** The diagram below shows the **request flow** (top-down): your terminal request flows through OpenCode → LiteLLM → to the model providers (Ollama local or cloud APIs).

```
┌─────────────────────────────────────────────────────────────────┐
│                        Your Terminal                             │
│  ┌─────────────┐                                                │
│  │  OpenCode   │  (AI Coding Agent)                             │
│  │  (via OCX)  │                                                │
│  └──────┬──────┘                                                │
│         │  OpenAI-compatible API                                 │
│         ▼                                                        │
│  ┌─────────────────────┐                                        │
│  │     LiteLLM         │  (Gateway: load balance, fallback,    │
│  │   (Port 4000)       │   virtual keys, budgets, logging)     │
│  └──────────┬──────────┘                                        │
│             │                                                    │
│      ┌──────┴──────┐                                            │
│      ▼             ▼                                             │
│ ┌─────────┐  ┌──────────┐                                        │
│ │ Ollama  │  │  Cloud   │                                        │
│ │(Local)  │  │ Providers│                                        │
│ │Port 11434│ │(OpenAI,  │                                        │
│ └─────────┘  │Anthropic,│                                        │
│              │  etc.)   │                                        │
│              └──────────┘                                        │
└─────────────────────────────────────────────────────────────────┘
```

---

## Quick Reference

| Service | Default Port | Config Location |
|---------|--------------|-----------------|
| Ollama | 11434 | `~/.ollama/` or `/etc/ollama/` |
| LiteLLM | 4000 | `docker-compose.yml` + `.env` |
| OpenCode | — | `~/.config/opencode/` |
| OCX Profiles | — | `~/.config/opencode/profiles/` |

---

## Related: Hermes Agent Toolkit

Using Hermes Agent instead of (or next to) OpenCode? See [hermes-agent-toolkit/](hermes-agent-toolkit/README.md) for features you can adopt, such as the Metis and Momus plan-review advisors.

---

## Useful Links

- **Ollama:** <https://ollama.com/> · <https://docs.ollama.com/>
- **LiteLLM:** <https://docs.litellm.ai/> · <https://github.com/BerriAI/litellm>
- **OpenCode:** <https://opencode.ai/> · <https://opencode.ai/docs>
- **OCX:** <https://ocx.kdco.dev/> · <https://github.com/kdcokenny/ocx>
- **Oh-My-Opencode-Slim:** <https://github.com/alvinunreal/oh-my-opencode-slim>
- **TweakOC (Profiles):** <https://tweakoc.com/>
- **OCX Kit:** <https://ocx-kit.kdco.dev/>

---

## License

MIT — Feel free to use, modify, and share.