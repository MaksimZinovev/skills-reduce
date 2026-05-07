"""constraints.py — budget, passes, and scorecard enforcement."""

import json
from pathlib import Path

_cfg = None

def _config() -> dict:
    global _cfg
    if _cfg is None:
        _cfg = json.loads(Path("config/constraints.json").read_text())
    return _cfg


class ConstraintState:
    """Tracks global consumption across all chunks and passes."""

    def __init__(self):
        cfg = _config()
        self.budget_enabled    = cfg["budget"]["enabled"]
        self.max_tokens        = cfg["budget"]["max_tokens"]
        self.cost_per_token    = cfg["budget"]["cost_per_token"]
        self.max_cost          = cfg["budget"]["max_cost_usd"]

        self.passes_enabled    = cfg["max_passes"]["enabled"]
        self.max_passes        = cfg["max_passes"]["value"]

        self.scorecard_enabled = cfg["scorecard"]["enabled"]
        self.floor             = cfg["scorecard"]["completeness_floor"]

        self.tokens_used       = 0
        self.forced_stops      = 0

    @property
    def cost_used(self) -> float:
        return self.tokens_used * self.cost_per_token

    def budget_ok(self) -> bool:
        if not self.budget_enabled:
            return True
        return self.tokens_used < self.max_tokens and self.cost_used < self.max_cost

    def passes_ok(self, passes_done: int) -> bool:
        if not self.passes_enabled:
            return True
        return passes_done < self.max_passes

    def scorecard_done(self, scorecard: dict) -> bool:
        """Returns True if scorecard says chunk is complete."""
        if not self.scorecard_enabled:
            return False
        return scorecard.get("completeness", 0.0) >= self.floor

    def consume(self, tokens: int):
        self.tokens_used += tokens

    def force_stop(self):
        self.forced_stops += 1

    def summary(self) -> dict:
        return {
            "tokens_used":   self.tokens_used,
            "cost_usd":      round(self.cost_used, 4),
            "forced_stops":  self.forced_stops,
        }
