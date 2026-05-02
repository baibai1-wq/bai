"""Base agent class for Sentinel multi-agent system."""

from anthropic import Anthropic

from sentinel.config import Config


class BaseAgent:
    """Base class for all analysis agents."""

    name: str = "base"
    description: str = "Base agent"

    def __init__(self, config: Config):
        self.config = config
        self.client = Anthropic(api_key=config.api_key)

    def _call_claude(self, system_prompt: str, user_prompt: str) -> str:
        """Call Claude API with given prompts."""
        response = self.client.messages.create(
            model=self.config.model,
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        return response.content[0].text

    def analyze(self, context: dict) -> dict:
        """Run analysis. Override in subclasses."""
        raise NotImplementedError
