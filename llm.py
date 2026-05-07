"""llm.py — single abstraction for any CLI-based LLM tool."""

import json
import subprocess
import sys
from pathlib import Path

_cfg = None

def _config() -> dict:
    global _cfg
    if _cfg is None:
        _cfg = json.loads(Path("config/llm.json").read_text())
    return _cfg


def call(system: str, user: str) -> str:
    """
    Call the configured LLM CLI tool.
    Returns raw string response.
    Raises RuntimeError on non-zero exit.
    """
    cfg   = _config()
    tool  = cfg["tool"]
    model = cfg["model"]
    flags = cfg.get("flags", [])

    prompt = f"SYSTEM:\n{system}\n\nUSER:\n{user}"

    # --- Claude CLI ---
    if tool == "claude":
        cmd = ["claude", "-p", prompt, "--model", model] + flags

    # --- Ollama CLI ---
    elif tool == "ollama":
        cmd = ["ollama", "run", model, prompt] + flags

    # --- OpenAI CLI ---
    elif tool == "openai":
        cmd = ["openai", "api", "chat.completions.create",
               "-m", model,
               "-g", "user", prompt] + flags

    else:
        raise ValueError(f"Unknown LLM tool: {tool}")

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        raise RuntimeError(f"LLM call failed:\n{result.stderr}")

    return result.stdout.strip()


def call_json(system: str, user: str) -> dict:
    """Call LLM and parse JSON response. Retries once on parse failure."""
    raw = call(system, user)

    # strip markdown fences if model adds them
    clean = raw.strip()
    if clean.startswith("```"):
        lines = clean.splitlines()
        clean = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])

    try:
        return json.loads(clean)
    except json.JSONDecodeError:
        # retry once with explicit nudge
        nudge = "You must respond with valid JSON only. No prose. No markdown.\n\n" + user
        raw2  = call(system, nudge)
        clean2 = raw2.strip()
        if clean2.startswith("```"):
            lines  = clean2.splitlines()
            clean2 = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])
        return json.loads(clean2)
