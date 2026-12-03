import argparse
import json
from collections import Counter
from pathlib import Path

from contract_data import read_jsonl


def summarize(runs: int, passed: int) -> dict:
    return {"runs": runs, "pass": passed, "pass_rate": passed / runs if runs else 0.0}


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize graded model outputs.")
    parser.add_argument("--kept", type=Path, default=Path("data/kept.jsonl"))
    parser.add_argument("--rejected", type=Path, default=Path("data/rejected.jsonl"))
    parser.add_argument("--out", type=Path, default=Path("data/stats.json"))
    args = parser.parse_args()
    if args.out.resolve() in (args.kept.resolve(), args.rejected.resolve()):
        parser.error("--out must differ from both input paths")

    kept = read_jsonl(args.kept)
    rejected = read_jsonl(args.rejected)
    reasons = Counter({"no answer found": 0, "bad format": 0, "wrong": 0, "stale task": 0})
    reasons.update(row["reason"].split(":", 1)[0] for row in rejected)
    difficulty_runs = Counter(row["seed"] % 3 for row in kept + rejected)
    difficulty_pass = Counter(row["seed"] % 3 for row in kept)
    by_difficulty = {
        difficulty: summarize(difficulty_runs[difficulty], difficulty_pass[difficulty])
        for difficulty in range(3)
    }
    k_by_task = Counter(row["task_id"] for row in kept + rejected)
    passes_by_task = Counter(row["task_id"] for row in kept)
    all_pass = sum(passes_by_task[task_id] == runs for task_id, runs in k_by_task.items())
    all_fail = len(k_by_task) - len(passes_by_task)
    mixed = len(k_by_task) - all_pass - all_fail

    total_runs = len(kept) + len(rejected)
    pass_rate = summarize(total_runs, len(kept))["pass_rate"]
    stats = {
        "total_runs": total_runs,
        "kept": len(kept),
        "rejected": len(rejected),
        "pass_rate": pass_rate,
        "rejected_by_reason": dict(sorted(reasons.items())),
        "by_difficulty": by_difficulty,
        "tasks": {"all_pass": all_pass, "all_fail": all_fail, "mixed": mixed},
        "k_by_task": dict(sorted(k_by_task.items())),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"- Total runs: {total_runs}")
    print(f"- Kept: {len(kept)}")
    print(f"- Rejected: {len(rejected)}")
    print(f"- Pass rate: {pass_rate:.2%}")
    print("\n| Rejection reason | Count |\n| --- | ---: |")
    for reason, count in stats["rejected_by_reason"].items():
        print(f"| {reason} | {count} |")
    print("\n| Difficulty | Runs | Pass | Pass rate |\n| ---: | ---: | ---: | ---: |")
    for difficulty, counts in by_difficulty.items():
        print(f"| {difficulty} | {counts['runs']} | {counts['pass']} | {counts['pass_rate']:.2%} |")
    print(f"\n- Tasks with all PASS: {all_pass}")
    print(f"- Tasks with all FAIL: {all_fail}")
    print(f"- Tasks with mixed PASS and FAIL: {mixed}")
    print("\n| Task | Observed k |\n| --- | ---: |")
    for task_id, runs in stats["k_by_task"].items():
        print(f"| {task_id} | {runs} |")


if __name__ == "__main__":
    main()
