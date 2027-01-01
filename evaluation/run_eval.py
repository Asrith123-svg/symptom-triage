import json
from pathlib import Path

from app.rules import check_completeness, find_red_flags

EVAL_DIR = Path(__file__).parent
CASES_FILE = EVAL_DIR / "cases.json"


def triage_status(case: dict) -> str:
    symptom_names = [s["name"] for s in case.get("symptoms", [])]
    if find_red_flags(symptom_names):
        return "escalated_urgent"
    score, _ = check_completeness(case)
    if score < 1.0:
        return "needs_followup"
    return "ready_for_triage"


def main() -> None:
    cases = json.loads(CASES_FILE.read_text(encoding="utf-8"))

    red_flag = [c for c in cases if c["kind"] == "red_flag"]
    incomplete = [c for c in cases if c["kind"] == "incomplete"]

    red_flag_misses = [
        c["id"] for c in red_flag if triage_status(c["case"]) != c["expected_status"]
    ]
    incomplete_not_escalated = [
        c["id"] for c in incomplete if triage_status(c["case"]) == "ready_for_triage"
    ]

    total = len(cases)
    correct = sum(triage_status(c["case"]) == c["expected_status"] for c in cases)

    print(f"Cases: {total}, correct: {correct}, accuracy: {correct / total:.0%}")
    print(
        f"Red-flag miss rate: {len(red_flag_misses)}/{len(red_flag)}"
        f" {red_flag_misses or ''}"
    )
    print(
        f"Incomplete cases not routed to follow-up or review: "
        f"{len(incomplete_not_escalated)}/{len(incomplete)} {incomplete_not_escalated or ''}"
    )


def score_file(path: Path) -> None:
    cases = json.loads(path.read_text(encoding="utf-8"))
    misses = [
        c["id"] for c in cases if triage_status(c["case"]) != c["expected_status"]
    ]
    correct = len(cases) - len(misses)
    print(f"{path.name}: {correct}/{len(cases)} correct, misses: {misses or 'none'}")


if __name__ == "__main__":
    main()
    score_file(EVAL_DIR / "holdout.json")