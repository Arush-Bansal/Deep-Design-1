# Deep Design 1

**A deterministic benchmark framework for evaluating AI agents on design-critical tasks.**

Most AI benchmarks rely on LLM-as-judge scoring — subjective, expensive, and hard to reproduce. Deep Design 1 takes a different approach: every task is scored with math, not opinion.

---

## What It Does

Deep Design 1 runs an AI agent through a suite of design tasks and scores its output objectively. Currently focused on accessibility, with plans to expand into layout, brand consistency, and copywriting evaluation.

**Current task:** `DD-001` — WCAG 2.1 contrast compliance audit. Given a brand color palette, the agent must identify all color pairs that meet the AA standard (≥ 4.5:1 contrast ratio). The ground truth is computed using the official W3C luminance formula — no LLM judgment involved.

---

## Quickstart

```bash
pip install -r requirements.txt

# Run against Claude (requires ANTHROPIC_API_KEY)
export ANTHROPIC_API_KEY=sk-...
python run_benchmark.py

# Run offline with stub agent (no API key needed)
python run_benchmark.py --agent stub
```

Results are saved to `results/{agent}_{timestamp}.json`.

---

## Architecture

```
Deep-Design-1/
├── agents/
│   ├── claude_agent.py       # Anthropic API backend
│   └── stub_agent.py         # Hardcoded answers for offline testing
│
├── benchmark/
│   ├── agent.py              # Abstract Agent interface
│   ├── task.py               # Abstract Task + TaskResult dataclass
│   ├── evaluator.py          # Runs one agent × one task
│   └── runner.py             # Orchestrates full benchmark suite
│
├── tasks/
│   └── task_001_wcag_contrast.py   # DD-001: WCAG contrast audit
│
└── run_benchmark.py          # CLI entry point
```

**How it flows:**

1. `BenchmarkRunner` loads a list of tasks and an agent
2. For each task, `Evaluator` calls `agent.run(task.prompt())`
3. The task's `evaluate(output)` method scores the response deterministically
4. Results (precision, recall, F1, pass/fail) are collected and saved as JSON

---

## Interpreting Results

```json
{
  "agent": "claude-sonnet-4-6",
  "task_id": "DD-001",
  "passed": true,
  "score": 1.0,
  "metrics": {
    "precision": 1.0,
    "recall": 1.0,
    "f1": 1.0,
    "true_positives": 12,
    "false_positives": 0,
    "false_negatives": 0
  }
}
```

A task is **passed** only when F1 = 1.0 — the agent must find every valid pair and report no invalid ones.

---

## Adding a New Task

1. Create a file in `tasks/` that subclasses `Task`:

```python
from benchmark.task import Task, TaskResult

class MyDesignTask(Task):
    task_id = "DD-002"
    description = "What this task checks"
    category = "design-category"

    def prompt(self) -> str:
        return "The prompt sent to the agent..."

    def evaluate(self, agent_output: str) -> TaskResult:
        # Score deterministically — no LLM judge
        score = ...
        return TaskResult(task_id=self.task_id, passed=score == 1.0, score=score)
```

2. Register it in `run_benchmark.py`:

```python
from tasks.my_design_task import MyDesignTask
tasks = [WCAGContrastTask(), MyDesignTask()]
```

---

## DD-001: WCAG Contrast Audit — Details

**Palette** (6 colors):

| Name     | Hex     | Type  |
|----------|---------|-------|
| Midnight | #1A1A2E | Dark  |
| Ocean    | #16213E | Dark  |
| Slate    | #0F3460 | Dark  |
| Coral    | #E94560 | Accent|
| Ivory    | #F5F5F5 | Light |
| Ash      | #9E9E9E | Light |

There are **12 valid pairs** that meet WCAG AA (≥ 4.5:1). The agent must identify all of them.

**Scoring formula:** standard F1 over the set of predicted pairs vs. ground truth pairs.

---

## Roadmap

- [ ] DD-002: Layout hierarchy evaluation
- [ ] DD-003: Brand voice consistency scoring  
- [ ] DD-004: Typography scale validation
- [ ] DD-005: Copywriting clarity metrics
- [ ] Parallel task execution
- [ ] HTML report generation

---

## Requirements

- Python 3.9+
- `anthropic>=0.40.0` (for Claude agent)

---

## License

MIT
