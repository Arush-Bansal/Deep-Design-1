"""Offline smoke-test agent — returns a hardcoded correct answer for DD-001."""
from benchmark.agent import Agent


_DD001_CORRECT_ANSWER = """\
Ash on Midnight
Ash on Ocean
Ash on Slate
Ivory on Midnight
Ivory on Ocean
Ivory on Slate
Midnight on Ash
Midnight on Ivory
Ocean on Ash
Ocean on Ivory
Slate on Ash
Slate on Ivory
"""


class StubAgent(Agent):
    name = "stub"
    version = "0.1.0"

    def run(self, prompt: str) -> str:
        return _DD001_CORRECT_ANSWER
