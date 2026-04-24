from __future__ import annotations
import json
import time
from pathlib import Path
from typing import List

from .agent import Agent
from .task import Task, TaskResult
from .evaluator import Evaluator


class BenchmarkRunner:
    """Runs an agent against a suite of tasks and writes a JSON results file."""

    def __init__(self, tasks: List[Task], output_dir: str = "results"):
        self.tasks = tasks
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self._evaluator = Evaluator()

    def run(self, agent: Agent) -> List[TaskResult]:
        results: List[TaskResult] = []
        for task in self.tasks:
            print(f"  [{task.task_id}] {task.description} ... ", end="", flush=True)
            result = self._evaluator(agent, task)
            status = "PASS" if result.passed else "FAIL"
            print(f"{status}  score={result.score:.2f}")
            results.append(result)

        self._save(agent, results)
        self._print_summary(agent, results)
        return results

    def _save(self, agent: Agent, results: List[TaskResult]) -> None:
        timestamp = int(time.time())
        path = self.output_dir / f"{agent.name}_{timestamp}.json"
        payload = {
            "agent": agent.name,
            "version": agent.version,
            "results": [
                {
                    "task_id": r.task_id,
                    "passed": r.passed,
                    "score": r.score,
                    "details": r.details,
                }
                for r in results
            ],
        }
        path.write_text(json.dumps(payload, indent=2))
        print(f"\n  Results saved to {path}")

    def _print_summary(self, agent: Agent, results: List[TaskResult]) -> None:
        total = len(results)
        passed = sum(1 for r in results if r.passed)
        avg_score = sum(r.score for r in results) / total if total else 0
        print(f"\n  {agent.name} | {passed}/{total} passed | avg score {avg_score:.2f}")
