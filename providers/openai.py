import subprocess

from .base import BaseLLMProvider


class OpenAIProvider(BaseLLMProvider):
    def __init__(self, model: str, flags: list[str] | None = None):
        self.model = model
        self.flags = flags or []

    def call(self, system: str, user: str) -> str:
        prompt = f"SYSTEM:\n{system}\n\nUSER:\n{user}"
        cmd = [
            "openai",
            "api",
            "chat.completions.create",
            "-m",
            self.model,
            "-g",
            "user",
            prompt,
        ] + self.flags
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"OpenAI call failed:\n{result.stderr}")
        return result.stdout.strip()

    def name(self) -> str:
        return "openai"
