from __future__ import annotations
import os
import anthropic
from benchmark.agent import Agent


class ClaudeAgent(Agent):
    """Reference agent backed by the Anthropic Claude API."""

    name = "claude"
    version = "claude-sonnet-4-6"

    def __init__(self, model: str = "claude-sonnet-4-6"):
        self.model = model
        self._client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    def run(self, prompt: str) -> str:
        message = self._client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text
