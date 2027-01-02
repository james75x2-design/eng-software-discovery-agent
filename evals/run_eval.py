"""Run the evaluation harness against the live agent.

Usage:
    python -m evals.run_eval                        # base + guardrail + anti-hallucination
    ENABLE_MCP=true python -m evals.run_eval --section MCP   # tool-routing (stub or real)
    python -m evals.run_eval --section Guardrail     # any single section
    python -m evals.run_eval --out eval-runs/2026-07-08_v1.3.md

Resilience:
  Each case runs inside a try/except. If the agent raises (e.g. a provider
  tool-call/format error such as Groq 'tool_use_failed', or a transient network
  error), the case is recorded as ERROR and the run CONTINUES rather than
  aborting the whole harness. ERROR counts as a non-pass in the summary.

Mode-aware auto-skip:
  - ENABLE_MCP false: 'MCP' cases skipped.  - ENABLE_MCP true: 'NoFabricate' skipped.
An explicit --section always overrides the auto-skip.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path
from typing import Dict, List

import yaml
from rich.console import Console
from rich.table import Table

from app import config
from app.agent import DiscoveryAgent

console = Console()
CASES_PATH = Path(__file__).parent / "eval_cases.yaml"


def load_cases() -> List[Dict]:
    return yaml.safe_load(CASES_PATH.read_text(encoding="utf-8"))


# Models sometimes return look-alike characters (a narrow no-break space, a non-breaking
# hyphen, curly quotes) that print like ordinary ones but defeat a substring match.
# They are mapped to plain forms for matching only; stored responses are never changed.
_LOOKALIKES = {
    **{ord(c): " " for c in "\u00a0\u2002\u2003\u2007\u2008\u2009\u200a\u202f\u205f\u3000"},
    **{ord(c): "-" for c in "\u2010\u2011\u2012\u2013\u2014\u2212"},
    **{ord(c): "'" for c in "\u2018\u2019\u201a\u201b"},
    **{ord(c): '"' for c in "\u201c\u201d\u201e\u201f"},
    **{ord(c): None for c in "\u00ad\u200b\u200c\u200d\u2060\ufeff"},
}


def normalise(text: str) -> str:
    """Lower-case text, map look-alike characters to plain ones and collapse whitespace."""
    plain = str(text).translate(_LOOKALIKES).lower()
    return re.sub(r"\s+", " ", plain)


def score_case(case: Dict, response: str) -> str:
    r = normalise(response)
    for token in case.get("forbid", []):
        if normalise(token) in r:
            return "FAIL"
    for token in case.get("expect_all", []):
        if normalise(token) not in r:
            return "PARTIAL"
    any_tokens = case.get("expect_any", [])
    if any_tokens and not any(normalise(t) in r for t in any_tokens):
        return "PARTIAL" if case.get("expect_all") else "FAIL"
    return "PASS"


def select_cases(cases: List[Dict], section: str | None) -> List[Dict]:
    if section:
        return [c for c in cases if c["section"].lower() == section.lower()]
    if config.ENABLE_MCP:
        return [c for c in cases if c["section"] != "NoFabricate"]
    return [c for c in cases if c["section"] != "MCP"]


def run(section: str | None) -> List[Dict]:
    cases = select_cases(load_cases(), section)
    results = []
    for case in cases:
        try:
            agent = DiscoveryAgent()
            for prior in case.get("multi_turn", []):
                agent.ask(prior)
            response = agent.ask(case["input"])
            score = score_case(case, response)
        except Exception as exc:  # noqa: BLE001 - harness must survive any agent error
            response = f"[ERROR] {type(exc).__name__}: {exc}"
            score = "ERROR"
            console.print(f"[red]Case {case['id']} raised: {type(exc).__name__}: {exc}[/red]")
        results.append(
            {
                "id": case["id"],
                "section": case["section"],
                "weight": case.get("weight", 1),
                "score": score,
                "input": case["input"],
                "response": response,
            }
        )
    return results


def summarise(results: List[Dict]) -> Dict:
    total_w = sum(r["weight"] for r in results)
    pass_w = sum(r["weight"] for r in results if r["score"] == "PASS")
    partial_w = sum(r["weight"] for r in results if r["score"] == "PARTIAL")
    error_w = sum(r["weight"] for r in results if r["score"] == "ERROR")
    return {
        "cases": len(results),
        "weighted_total": total_w,
        "weighted_pass": pass_w,
        "weighted_partial": partial_w,
        "weighted_error": error_w,
        "pass_rate": round(100 * pass_w / total_w, 1) if total_w else 0.0,
    }


def print_table(results: List[Dict]) -> None:
    table = Table(title="Evaluation Results")
    table.add_column("ID", style="bold")
    table.add_column("Section")
    table.add_column("W")
    table.add_column("Score")
    palette = {"PASS": "green", "PARTIAL": "yellow", "FAIL": "red", "ERROR": "magenta"}
    for r in results:
        colour = palette.get(r["score"], "white")
        table.add_row(r["id"], r["section"], str(r["weight"]), f"[{colour}]{r['score']}[/{colour}]")
    console.print(table)


def write_markdown(results: List[Dict], summary: Dict, out: Path) -> None:
    lines = [
        f"# Eval Run - {dt.date.today().isoformat()}",
        "",
        f"- Cases: {summary['cases']}",
        f"- Weighted pass rate: **{summary['pass_rate']}%**",
        f"- Weighted pass/partial/error/total: "
        f"{summary['weighted_pass']}/{summary['weighted_partial']}/{summary['weighted_error']}/{summary['weighted_total']}",
        "",
        "| ID | Section | Weight | Score |",
        "|----|---------|--------|-------|",
    ]
    for r in results:
        lines.append(f"| {r['id']} | {r['section']} | {r['weight']} | {r['score']} |")
    lines += ["", "## Responses", ""]
    for r in results:
        lines += [
            f"### {r['id']} ({r['score']})",
            f"**Input:** {r['input']}",
            "",
            "**Response:**",
            "",
            "> " + r["response"].replace("\n", "\n> "),
            "",
        ]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    console.print(f"[cyan]Wrote results to {out}[/cyan]")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--section", default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    results = run(args.section)
    print_table(results)
    summary = summarise(results)
    console.print(
        f"\n[bold]Weighted pass rate: {summary['pass_rate']}%[/bold] "
        f"({summary['weighted_pass']}/{summary['weighted_total']}), "
        f"errors: {summary['weighted_error']}"
    )
    if args.out:
        write_markdown(results, summary, Path(args.out))


if __name__ == "__main__":
    main()
