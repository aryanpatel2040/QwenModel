# Local Qwen Terminal Chatbot (Mac + Ollama)

A beginner-friendly chatbot that runs **100% locally on your Mac** using Python and [Ollama](https://ollama.com/).

- No remote GPU server, SSH tunnel, or API key required.
- Configured for **Apple M1 with 8 GB RAM** using **`qwen2.5:3b`** (~1.9 GB download, smooth and responsive with `num_ctx=4096`).

## Project Structure

```text
QWEN MODEL/
├── chat.py           # Terminal chatbot connected to Ollama's local API
├── requirements.txt  # Python packages (requests, python-dotenv)
├── setup_mac.sh      # Sets up .venv, installs Python packages, and creates .env
├── .env.example      # Example settings for Ollama host, model, and options
├── .gitignore        # Ignores .venv, .env, caches, and logs
└── README.md         # This guide
```

---

## Step 1: Install Ollama

Using Homebrew (already installed on your Mac):

```bash
brew install ollama
```

---

## Step 2: Start Ollama

Run this in a Terminal tab and leave it open while chatting (or use `brew services start ollama` if you want it running in the background automatically):

```bash
ollama serve
```

---

## Step 3: Download `qwen2.5:3b`

In a **new** Terminal tab, download the recommended Qwen model (~1.9 GB):

```bash
ollama pull qwen2.5:3b
```

*(Optional tip: if you ever want an even lighter model while running many heavy apps, you can switch `.env` to `OLLAMA_MODEL=qwen2.5:1.5b` and run `ollama pull qwen2.5:1.5b`.)*

---

## Step 4: Set Up the Python Environment

Inside the `QWEN MODEL` folder:

```bash
bash setup_mac.sh
```

This reuses (or creates) `.venv/`, installs `requests` and `python-dotenv`, and creates `.env` if you don't already have one. It does **not** install Ollama or download any model.

---

## Step 5: Run the Chatbot

Inside the `QWEN MODEL` folder:

```bash
source .venv/bin/activate && python chat.py
```

### Chat Commands

- `/clear` — clear conversation history
- `/help` — show available commands
- `exit` (or `Ctrl+C` / `Ctrl+D`) — quit the chatbot

---

## Optional: Remove Old Unused Package

Your `.venv` previously had `openai` installed from the earlier remote setup. If you want to clean it up, run (inside your activated `.venv`):

```bash
pip uninstall openai
```

---

## Tips for Apple M1 (8 GB RAM)

- Keep `OLLAMA_MODEL=qwen2.5:3b` and `OLLAMA_NUM_CTX=4096` in `.env` for smooth performance without heavy memory swapping.
- To free RAM after chatting, stop `ollama serve` with `Ctrl+C` (or run `ollama stop qwen2.5:3b` to unload the model from memory).
