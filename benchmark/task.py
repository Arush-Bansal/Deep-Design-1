from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class TaskResult:
    task_id: str
    passed: bool
    score: float          # 0.0 – 1.0
    agent_output: Any
    details: dict = field(default_factory=dict)


class Task(ABC):
    """Base class for all Deep Design benchmark tasks.

    Tasks cover design editing and marketing workflows:
    brand consistency, copy evaluation, accessibility, layout critique, etc.
    """

    task_id: str
    description: str
    category: str         # e.g. "accessibility", "copywriting", "brand", "layout"

    @abstractmethod
    def prompt(self) -> str:
        """Prompt sent verbatim to the agent."""

    @abstractmethod
    def evaluate(self, agent_output: str) -> TaskResult:
        """
        Score deterministically — same output must always yield the same score.
        No LLM-as-judge here; use rule-based or mathematical checks.
        """
