from __future__ import annotations
from typing import List
from .task import Task, TaskResult
from .agent import Agent


class Evaluator:
    """Runs one agent against one task and returns a TaskResult."""

    def __call__(self, agent: Agent, task: Task) -> TaskResult:
        raw_output = agent.run(task.prompt())
        result = task.evaluate(raw_output)
        return result
