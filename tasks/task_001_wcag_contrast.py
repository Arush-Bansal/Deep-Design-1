"""
Task DD-001 — WCAG 2.1 Contrast Compliance Audit

Given a brand palette, the agent must list every foreground/background pair
that meets WCAG 2.1 Level AA (contrast ratio ≥ 4.5 : 1 for normal text).

Why this task is fully deterministic:
  Contrast ratio is calculated via the official WCAG relative-luminance formula.
  There is exactly one correct set of compliant pairs for any given palette.
  Evaluation parses the agent's answer and checks it against that set — no
  LLM judge, no fuzzy matching, pure math.
"""

from __future__ import annotations
import re
from itertools import permutations
from benchmark.task import Task, TaskResult


# ---------------------------------------------------------------------------
# WCAG 2.1 relative-luminance helpers
# ---------------------------------------------------------------------------

def _linearise(c: int) -> float:
    """Convert 0-255 sRGB channel to linear light value."""
    s = c / 255.0
    return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4


def _luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return 0.2126 * _linearise(r) + 0.7152 * _linearise(g) + 0.0722 * _linearise(b)


def contrast_ratio(fg: str, bg: str) -> float:
    l1 = _luminance(fg)
    l2 = _luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


# ---------------------------------------------------------------------------
# Task definition
# ---------------------------------------------------------------------------

PALETTE = {
    "Midnight":  "#1A1A2E",
    "Ocean":     "#16213E",
    "Slate":     "#0F3460",
    "Coral":     "#E94560",
    "Ivory":     "#F5F5F5",
    "Ash":       "#9E9E9E",
}

AA_THRESHOLD = 4.5   # WCAG 2.1 Level AA, normal text


def _ground_truth() -> set[tuple[str, str]]:
    """Pre-compute every (fg, bg) pair that passes AA. Used in evaluate()."""
    passing = set()
    names = list(PALETTE.keys())
    for fg_name, bg_name in permutations(names, 2):
        ratio = contrast_ratio(PALETTE[fg_name], PALETTE[bg_name])
        if ratio >= AA_THRESHOLD:
            passing.add((fg_name, bg_name))
    return passing


_GROUND_TRUTH: set[tuple[str, str]] = _ground_truth()


class WCAGContrastTask(Task):
    task_id = "DD-001"
    description = "WCAG 2.1 AA contrast audit for a 6-colour brand palette"
    category = "accessibility"

    def prompt(self) -> str:
        palette_lines = "\n".join(
            f"  {name}: {hex_val}" for name, hex_val in PALETTE.items()
        )
        return f"""\
You are a design accessibility auditor.

Brand palette:
{palette_lines}

Task:
List every foreground / background colour pair from this palette that meets
WCAG 2.1 Level AA contrast for normal body text (contrast ratio ≥ 4.5 : 1).

Rules:
- Use only the colour names above, not hex codes, in your answer.
- Format each passing pair on its own line as:  FG on BG
- Do not include pairs that fail.
- Do not include a pair and its reverse unless both independently pass.
- No extra commentary — only the list.
"""

    def evaluate(self, agent_output: str) -> TaskResult:
        """
        Parse the agent's list and compare against the mathematical ground truth.

        Scoring:
          precision  = correct pairs reported / total pairs reported
          recall     = correct pairs reported / total pairs that actually pass
          F1         = harmonic mean (final score)
        """
        reported: set[tuple[str, str]] = set()
        color_names = set(PALETTE.keys())

        for line in agent_output.splitlines():
            # Accept "X on Y", "X / Y", "X - Y", "X, Y"
            m = re.search(
                r"(\b(?:" + "|".join(color_names) + r")\b).{1,5}(\b(?:"
                + "|".join(color_names) + r")\b)",
                line,
                re.IGNORECASE,
            )
            if m:
                fg = m.group(1).capitalize()
                bg = m.group(2).capitalize()
                # Normalize capitalization to match PALETTE keys
                fg = next((k for k in color_names if k.lower() == fg.lower()), fg)
                bg = next((k for k in color_names if k.lower() == bg.lower()), bg)
                if fg != bg:
                    reported.add((fg, bg))

        correct = reported & _GROUND_TRUTH
        tp = len(correct)
        fp = len(reported) - tp
        fn = len(_GROUND_TRUTH) - tp

        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall    = tp / (tp + fn) if (tp + fn) else 0.0
        f1        = (2 * precision * recall / (precision + recall)
                     if (precision + recall) else 0.0)

        passed = f1 == 1.0   # strict: perfect recall AND precision

        return TaskResult(
            task_id=self.task_id,
            passed=passed,
            score=round(f1, 4),
            agent_output=agent_output,
            details={
                "ground_truth_pairs": len(_GROUND_TRUTH),
                "reported_pairs": len(reported),
                "true_positives": tp,
                "false_positives": fp,
                "false_negatives": fn,
                "precision": round(precision, 4),
                "recall": round(recall, 4),
                "correct_pairs": sorted(correct),
                "missed_pairs": sorted(_GROUND_TRUTH - correct),
                "wrong_pairs": sorted(reported - _GROUND_TRUTH),
            },
        )
