"""Simple terminal chatbot talking to a local Qwen model via Ollama's local API."""

import json
import os
import sys

import requests
from dotenv import load_dotenv


def load_config() -> dict:
    """Load local Ollama settings from .env with safe defaults for an 8 GB M1 Mac."""
    load_dotenv()

    host = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434").strip().rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:3b").strip()
    system_prompt = os.getenv(
        "OLLAMA_SYSTEM_PROMPT",
        "You are a helpful, concise assistant.",
    ).strip()

    try:
        temperature = float(os.getenv("OLLAMA_TEMPERATURE", "0.7"))
    except ValueError:
        print("Invalid OLLAMA_TEMPERATURE in .env; falling back to 0.7.", file=sys.stderr)
        temperature = 0.7

    try:
        max_tokens = int(os.getenv("OLLAMA_MAX_TOKENS", "1024"))
    except ValueError:
        print("Invalid OLLAMA_MAX_TOKENS in .env; falling back to 1024.", file=sys.stderr)
        max_tokens = 1024

    try:
        num_ctx = int(os.getenv("OLLAMA_NUM_CTX", "4096"))
    except ValueError:
        print("Invalid OLLAMA_NUM_CTX in .env; falling back to 4096.", file=sys.stderr)
        num_ctx = 4096

    return {
        "host": host,
        "chat_url": f"{host}/api/chat",
        "model": model,
        "system_prompt": system_prompt,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "num_ctx": num_ctx,
    }


def print_help() -> None:
    print("Commands:")
    print("  /clear  - Clear conversation history")
    print("  /help   - Show this help message")
    print("  exit    - Quit the chatbot (or press Ctrl+C / Ctrl+D)")


def stream_chat_reply(config: dict, messages: list[dict]) -> str:
    """Send conversation history to Ollama and stream the assistant's reply."""
    payload = {
        "model": config["model"],
        "messages": messages,
        "stream": True,
        "options": {
            "temperature": config["temperature"],
            "num_predict": config["max_tokens"],
            "num_ctx": config["num_ctx"],
        },
    }

    reply_parts: list[str] = []
    with requests.post(
        config["chat_url"],
        json=payload,
        stream=True,
        timeout=(10, 180),
    ) as response:
        if response.status_code == 404:
            raise LookupError(f"Model '{config['model']}' is not available in Ollama.")
        response.raise_for_status()

        for raw_line in response.iter_lines(decode_unicode=True):
            if not raw_line:
                continue
            chunk = json.loads(raw_line)
            if "error" in chunk:
                raise RuntimeError(chunk["error"])

            delta = chunk.get("message", {}).get("content", "")
            if delta:
                print(delta, end="", flush=True)
                reply_parts.append(delta)

            if chunk.get("done"):
                break

    print()
    return "".join(reply_parts)


def main() -> None:
    config = load_config()
    messages = [{"role": "system", "content": config["system_prompt"]}]

    print("=" * 55)
    print("Qwen Local Terminal Chatbot (Ollama)")
    print(f"Endpoint : {config['chat_url']}")
    print(f"Model    : {config['model']}")
    print("Type /help for commands or 'exit' to quit.")
    print("=" * 55)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        lowered = user_input.lower()
        if lowered in {"exit", "quit", "/exit", "/quit"}:
            print("Goodbye!")
            break
        if lowered == "/clear":
            messages = [{"role": "system", "content": config["system_prompt"]}]
            print("Conversation history cleared.")
            continue
        if lowered == "/help":
            print_help()
            continue

        messages.append({"role": "user", "content": user_input})
        print("Qwen: ", end="", flush=True)

        try:
            full_reply = stream_chat_reply(config, messages)
            if full_reply:
                messages.append({"role": "assistant", "content": full_reply})
            else:
                messages.pop()
                print("[No text returned by Ollama.]")

        except LookupError as exc:
            messages.pop()
            print(
                f"\n[Model not found] {exc}\n"
                f"Download it first with: ollama pull {config['model']}"
            )
        except requests.exceptions.ConnectionError:
            messages.pop()
            print(
                f"\n[Connection failed] Could not reach Ollama at {config['host']}.\n"
                "Make sure Ollama is running (open the Ollama app or run 'ollama serve')."
            )
        except requests.exceptions.Timeout:
            messages.pop()
            print("\n[Timeout] Ollama took too long to respond. Please try again.")
        except requests.exceptions.HTTPError as exc:
            messages.pop()
            print(f"\n[Ollama HTTP error] {exc}")
        except RuntimeError as exc:
            messages.pop()
            print(f"\n[Ollama error] {exc}")
        except json.JSONDecodeError:
            messages.pop()
            print("\n[Error] Received an unreadable response from Ollama.")
        except KeyboardInterrupt:
            messages.pop()
            print("\n[Response interrupted.]")


if __name__ == "__main__":
    main()
