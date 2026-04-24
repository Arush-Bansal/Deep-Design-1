from abc import ABC, abstractmethod


class Agent(ABC):
    """Interface every harness must implement to participate in Deep Design 1."""

    name: str       # shown in leaderboard rows
    version: str    # semver or commit SHA

    @abstractmethod
    def run(self, prompt: str) -> str:
        """Send prompt to the agent and return its raw text response."""
