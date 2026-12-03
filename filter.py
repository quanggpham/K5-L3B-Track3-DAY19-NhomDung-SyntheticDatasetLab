import argparse
import json
from pathlib import Path

import env
import verifier
from contract_data import build_prompt, read_jsonl


def main() -> None:
    parser = argparse.ArgumentParser(description="Grade raw model outputs.")
    parser.add_argument("--raw", type=Path, default=Path("data/raw.jsonl"))
    parser.add_argument("--kept", type=Path, default=Path("data/kept.jsonl"))
    parser.add_argument("--rejected", type=Path, default=Path("data/rejected.jsonl"))
    args = parser.parse_args()
    if len({path.resolve() for path in (args.raw, args.kept, args.rejected)}) != 3:
        parser.error("--raw, --kept, and --rejected must use distinct files")

    records = read_jsonl(args.raw)
    args.kept.parent.mkdir(parents=True, exist_ok=True)
    args.rejected.parent.mkdir(parents=True, exist_ok=True)
    kept_count = 0
    with (
        args.kept.open("w", encoding="utf-8", newline="\n") as kept,
        args.rejected.open("w", encoding="utf-8", newline="\n") as rejected,
    ):
        for record in records:
            task = env.reset(record["seed"])
            if task["task_id"] != record["task_id"] or build_prompt(task) != record["prompt"]:
                verdict = {"pass": False, "reason": "stale task"}
            else:
                verdict = verifier.verify(task, record["output"])
            destination = kept if verdict["pass"] else rejected
            destination.write(json.dumps({**record, **verdict}, ensure_ascii=False) + "\n")
            kept_count += verdict["pass"]

    print(f"total={len(records)} kept={kept_count} rejected={len(records) - kept_count}")


if __name__ == "__main__":
    main()
