import subprocess

from .base import BaseLLMProvider


class ClaudeProvider(BaseLLMProvider):
    def __init__(self, model: str, flags: list[str] | None = None):
        self.model = model
        self.flags = flags or []

    def call(self, system: str, user: str) -> str:
        prompt = f"SYSTEM:\n{system}\n\nUSER:\n{user}"
        cmd = ["claude", "-p", prompt, "--model", self.model] + self.flags
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"Claude call failed:\n{result.stderr}")
        return result.stdout.strip()

    def name(self) -> str:
        return "claude"
