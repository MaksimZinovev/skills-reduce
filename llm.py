"""llm.py — thin wrapper: load provider from config, delegate calls."""

import json
from pathlib import Path

from providers import (
    BaseLLMProvider,
    ClaudeProvider,
    OllamaProvider,
    OpenAIProvider,
    PiProvider,
)

_REGISTRY: dict[str, type[BaseLLMProvider]] = {
    "claude": ClaudeProvider,
    "ollama": OllamaProvider,
    "openai": OpenAIProvider,
    "pi": PiProvider,
}

_provider: BaseLLMProvider | None = None


def _load_provider() -> BaseLLMProvider:
    cfg = json.loads(Path("config/llm.json").read_text())
    name = cfg["provider"]
    if name not in _REGISTRY:
        raise ValueError(f"Unknown provider: {name}")
    cls = _REGISTRY[name]
    kwargs = {"model": cfg["model"], "flags": cfg.get("flags", [])}
    if cls is PiProvider:
        kwargs["provider"] = cfg.get("llm_provider")
    return cls(**kwargs)


def _get_provider() -> BaseLLMProvider:
    global _provider
    if _provider is None:
        _provider = _load_provider()
    return _provider


def call(system: str, user: str) -> str:
    """Call the configured LLM provider. Returns raw string response."""
    return _get_provider().call(system, user)


def call_json(system: str, user: str) -> dict:
    """Call LLM and parse JSON response. Retries once on parse failure."""
    raw = call(system, user)

    # strip markdown fences if model adds them
    clean = raw.strip()
    if clean.startswith("```"):
        lines = clean.splitlines()
        clean = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])

    try:
        return json.loads(clean, strict=False)
    except json.JSONDecodeError:
        nudge = (
            "You must respond with valid JSON only. No prose. No markdown.\n\n" + user
        )
        raw2 = call(system, nudge)
        clean2 = raw2.strip()
        if clean2.startswith("```"):
            lines = clean2.splitlines()
            clean2 = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])
        return json.loads(clean2, strict=False)
