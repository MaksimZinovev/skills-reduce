import subprocess

from .base import BaseLLMProvider


class PiProvider(BaseLLMProvider):
    def __init__(
        self, model: str, flags: list[str] | None = None, provider: str | None = None
    ):
        self.model = model
        self.flags = flags or []
        self.provider = provider

    def call(self, system: str, user: str) -> str:
        cmd = [
            "pi",
            "-p",
            user,
            "--system-prompt",
            system,
            "--model",
            self.model,
            "--no-session",
            "--mode",
            "text",
        ]
        if self.provider:
            cmd += ["--provider", self.provider]
        cmd += self.flags
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"Pi call failed:\n{result.stderr}")
        return result.stdout.strip()

    def name(self) -> str:
        return "pi"
