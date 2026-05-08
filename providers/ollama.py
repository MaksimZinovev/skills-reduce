import re
import subprocess

from .base import BaseLLMProvider


class OllamaProvider(BaseLLMProvider):
    def __init__(self, model: str, flags: list[str] | None = None):
        self.model = model
        self.flags = flags or []

    @staticmethod
    def _sanitize(text: str) -> str:
        """Strip markdown escapes and syntax that trigger ollama CLI stdin parser bugs."""
        text = text.replace(r"\!", "!").replace(r"\(", "(").replace(r"\)", ")")
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
        text = text.replace("<", "").replace(">", "")
        text = text.replace("##", "")
        return text

    def call(self, system: str, user: str) -> str:
        prompt = f"SYSTEM:\n{system}\n\nUSER:\n{user}"
        prompt = self._sanitize(prompt)
        cmd = ["ollama", "run", self.model, "--hidethinking"] + self.flags
        result = subprocess.run(cmd, input=prompt, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"Ollama call failed:\n{result.stderr}")
        return result.stdout.strip()

    def name(self) -> str:
        return "ollama"
