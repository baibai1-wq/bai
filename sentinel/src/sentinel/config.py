"""Configuration management for Sentinel."""

import os
from dataclasses import dataclass, field


@dataclass
class Config:
    api_key: str = field(default_factory=lambda: os.environ.get("ANTHROPIC_API_KEY", ""))
    model: str = "claude-sonnet-4-6"
    max_tokens: int = 4096
    temperature: float = 0.3

    def validate(self) -> bool:
        if not self.api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY not set. Export it or pass --api-key."
            )
        return True
