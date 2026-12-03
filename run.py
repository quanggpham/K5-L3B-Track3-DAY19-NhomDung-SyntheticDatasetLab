import argparse
import json
import sys
from http.client import HTTPException
from pathlib import Path
from time import perf_counter
from urllib.request import Request, urlopen

import env
from contract_data import append_jsonl, build_prompt, make_raw_record, read_jsonl


def generate(url: str, model: str, prompt: str, options: dict) -> str:
    payload = {"model": model, "prompt": prompt, "stream": False, "options": options}
    request = Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST",
    )
    with urlopen(request, timeout=300) as response:
        result = json.load(response)
    if not isinstance(result, dict) or not isinstance(result.get("response"), str):
        raise ValueError("Ollama did not return a response string")
    return result["response"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate raw model outputs with Ollama.")
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--n", type=int, default=10)
    parser.add_argument("--k", type=int, default=4)
    parser.add_argument("--model", default="qwen2.5:3b")
    parser.add_argument("--out", type=Path, default=Path("data/raw.jsonl"))
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--num-predict", type=int, default=400)
    parser.add_argument("--host", default="http://localhost:11434")
    args = parser.parse_args()
    if args.n < 0 or args.k < 0:
        parser.error("--n and --k must be nonnegative")

    started = perf_counter()
    existing = {
        (row["task_id"], row["run_idx"], row["model"])
        for row in (read_jsonl(args.out) if args.out.exists() else [])
    }
    url = args.host.rstrip("/") + "/api/generate"
    written = skipped = errors = 0
    call_seconds = 0.0
    for seed in range(args.start, args.start + args.n):
        task = env.reset(seed)
        prompt = build_prompt(task)
        for run_idx in range(args.k):
            if (task["task_id"], run_idx, args.model) in existing:
                skipped += 1
                continue

            options = {
                "temperature": args.temperature,
                "num_predict": args.num_predict,
                "seed": seed * 1000 + run_idx,
            }
            call_started = perf_counter()
            try:
                output = generate(url, args.model, prompt, options)
            except (OSError, HTTPException, ValueError) as error:
                elapsed = perf_counter() - call_started
                call_seconds += elapsed
                errors += 1
                print(f"seed={seed} run_idx={run_idx} {elapsed:.2f}s error={error}", file=sys.stderr)
                continue

            elapsed = perf_counter() - call_started
            call_seconds += elapsed
            append_jsonl(args.out, make_raw_record(task, run_idx, args.model, prompt, output))
            written += 1
            lines = output.rstrip().splitlines()
            last_line = lines[-1][:40] if lines else ""
            print(f"seed={seed} run_idx={run_idx} {elapsed:.2f}s last_line={last_line!r}", flush=True)

    attempts = written + errors
    average = call_seconds / attempts if attempts else 0.0
    print(
        f"requested={args.n * args.k} written={written} skipped={skipped} errors={errors} "
        f"total_seconds={perf_counter() - started:.2f} average_seconds_per_call={average:.2f}"
    )


if __name__ == "__main__":
    main()
