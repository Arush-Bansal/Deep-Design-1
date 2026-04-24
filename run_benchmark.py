#!/usr/bin/env python3
"""
Deep Design 1 — entry point
Usage:
    python run_benchmark.py                      # runs ClaudeAgent
    python run_benchmark.py --agent stub         # runs StubAgent (offline smoke test)
"""

import argparse
from benchmark import BenchmarkRunner
from tasks import WCAGContrastTask


def make_agent(name: str):
    if name == "stub":
        from agents.stub_agent import StubAgent
        return StubAgent()
    from agents.claude_agent import ClaudeAgent
    return ClaudeAgent()


def main():
    parser = argparse.ArgumentParser(description="Deep Design 1 benchmark runner")
    parser.add_argument("--agent", default="claude", help="Agent to evaluate")
    args = parser.parse_args()

    tasks = [
        WCAGContrastTask(),
        # add more tasks here
    ]

    agent = make_agent(args.agent)
    runner = BenchmarkRunner(tasks=tasks, output_dir="results")

    print(f"\nDeep Design 1  |  agent={agent.name} v{agent.version}\n")
    runner.run(agent)


if __name__ == "__main__":
    main()
