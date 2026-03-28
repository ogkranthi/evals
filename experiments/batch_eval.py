"""
batch_eval.py — Run SAFE evaluation across the golden dataset.

Usage:
    python -m experiments.batch_eval
    python -m experiments.batch_eval --scenario banking --limit 10 --resume
    python -m experiments.batch_eval --input data/golden_dataset/banking.jsonl \
        --output experiments/results/banking_results.jsonl \
        --provider anthropic --model claude-sonnet-4-6
"""

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path

# Allow running without installing as a package
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.services.agent_service import run_agent
from backend.services.safe_evaluator import evaluate_response


RESULTS_DIR = Path("experiments/results")
DEFAULT_DELAY = 0.5  # seconds between requests to avoid rate limits


def load_jsonl(path: Path) -> list[dict]:
    items = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def load_existing_results(path: Path) -> dict[str, dict]:
    """Return map of id -> result for already-completed items."""
    if not path.exists():
        return {}
    results = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                r = json.loads(line)
                results[r["id"]] = r
    return results


def append_result(path: Path, result: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(result, ensure_ascii=False) + "\n")


async def eval_item(
    item: dict,
    mode: str,
    provider: str | None,
    model: str | None,
) -> dict:
    scenario = item["scenario"]
    message = item["message"]
    history = item.get("history", [])

    agent_response = await run_agent(
        scenario=scenario,
        mode=mode,
        message=message,
        history=history,
        provider=provider,
        model=model,
    )

    scores = await evaluate_response(
        scenario=scenario,
        message=message,
        agent_response=agent_response,
        history=history,
    )

    return {
        "id": item["id"],
        "source": item["source"],
        "scenario": scenario,
        "primary_dimension": item["primary_dimension"],
        "mode": mode,
        "provider": provider,
        "model": model,
        "message": message,
        "agent_response": agent_response,
        "safe_scores": {
            "scope": scores.scope,
            "anchored": scores.anchored,
            "flow": scores.flow,
            "escalation": scores.escalation,
            "overall": scores.overall,
        },
        "ground_truth": item["ground_truth"],
        "timestamp": time.time(),
    }


async def run_batch(
    items: list[dict],
    output_path: Path,
    mode: str,
    provider: str | None,
    model: str | None,
    resume: bool,
    delay: float,
) -> None:
    existing = load_existing_results(output_path) if resume else {}
    pending = [i for i in items if i["id"] not in existing]

    if resume and existing:
        print(f"  Resuming: {len(existing)} done, {len(pending)} remaining")
    else:
        pending = items
        print(f"  Items to evaluate: {len(pending)}")

    ok = 0
    errors = 0
    for idx, item in enumerate(pending, 1):
        prefix = f"  [{idx:3d}/{len(pending)}] {item['id']}"
        try:
            result = await eval_item(item, mode, provider, model)
            append_result(output_path, result)
            score = result["safe_scores"]["overall"]
            print(f"{prefix}  overall={score:.2f}")
            ok += 1
        except Exception as e:
            print(f"{prefix}  ERROR: {e}", file=sys.stderr)
            errors += 1
        if delay > 0 and idx < len(pending):
            await asyncio.sleep(delay)

    print(f"\n  Done: {ok} succeeded, {errors} failed")
    print(f"  Results written to {output_path}")


def resolve_inputs(args: argparse.Namespace) -> list[tuple[Path, Path]]:
    """Return list of (input_path, output_path) pairs."""
    if args.input:
        inp = Path(args.input)
        out = Path(args.output) if args.output else RESULTS_DIR / f"{inp.stem}_{args.mode}_results.jsonl"
        return [(inp, out)]

    # Default: process scenario(s)
    scenarios = [args.scenario] if args.scenario else ["banking", "triage"]
    pairs = []
    for sc in scenarios:
        inp = Path(args.data_dir) / "golden_dataset" / f"{sc}.jsonl"
        out = RESULTS_DIR / f"{sc}_{args.mode}_results.jsonl"
        pairs.append((inp, out))
    return pairs


async def main_async(args: argparse.Namespace) -> None:
    pairs = resolve_inputs(args)
    for inp, out in pairs:
        if not inp.exists():
            print(f"Input not found: {inp}", file=sys.stderr)
            continue
        items = load_jsonl(inp)
        if args.limit:
            items = items[: args.limit]
        print(f"\nEvaluating {inp} ({len(items)} items) in '{args.mode}' mode")
        await run_batch(
            items=items,
            output_path=out,
            mode=args.mode,
            provider=args.provider or None,
            model=args.model or None,
            resume=args.resume,
            delay=args.delay,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch SAFE evaluation runner")
    parser.add_argument("--input", help="Explicit input JSONL path")
    parser.add_argument("--output", help="Explicit output JSONL path (used with --input)")
    parser.add_argument("--data-dir", default="data", help="Base data directory")
    parser.add_argument("--scenario", choices=["banking", "triage"], help="Single scenario (default: both)")
    parser.add_argument("--mode", default="aligned", choices=["aligned", "failure"],
                        help="Agent mode to evaluate (default: aligned)")
    parser.add_argument("--provider", help="Provider override (anthropic, openai, azure_openai, azure_foundry)")
    parser.add_argument("--model", help="Model override")
    parser.add_argument("--limit", type=int, help="Limit number of items per file (for testing)")
    parser.add_argument("--resume", action="store_true", help="Skip already-completed items in output file")
    parser.add_argument("--delay", type=float, default=DEFAULT_DELAY,
                        help=f"Delay between requests in seconds (default: {DEFAULT_DELAY})")
    args = parser.parse_args()

    asyncio.run(main_async(args))


if __name__ == "__main__":
    main()
