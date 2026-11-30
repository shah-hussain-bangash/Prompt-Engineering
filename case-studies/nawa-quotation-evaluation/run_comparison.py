"""Run both NAWA prompts against the OpenAI Responses API and score the outputs."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from urllib.error import URLError
from urllib.request import Request, urlopen

from score import score_cases


ENDPOINT = "https://api.openai.com/v1/responses"
ROOT = Path(__file__).resolve().parent


def run_request(api_key, model, max_output_tokens, instructions, pages):
    payload = {
        "model": model,
        "max_output_tokens": max_output_tokens,
        "instructions": instructions,
        "input": json.dumps(pages, ensure_ascii=False),
        "store": False,
    }
    request = Request(
        ENDPOINT,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    with urlopen(request, timeout=60) as response:
        return json.load(response)


def extract_prediction(response):
    if response.get("status") != "completed":
        return None
    text = "".join(
        content["text"]
        for item in response.get("output", [])
        if item.get("type") == "message"
        for content in item.get("content", [])
        if content.get("type") == "output_text"
    )
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def evaluate(fixtures, prompts, model, max_output_tokens, api_key):
    predictions = {name: {} for name in prompts}
    responses = {name: {} for name in prompts}
    for index, case in enumerate(fixtures):
        # Alternate the order so neither prompt always runs first.
        order = list(prompts)
        if index % 2:
            order.reverse()
        for name in order:
            response = run_request(api_key, model, max_output_tokens, prompts[name], case["pages"])
            case_id = case["id"]
            responses[name][case_id] = response
            predictions[name][case_id] = extract_prediction(response)

    resolved_models = {
        response.get("model") for run in responses.values() for response in run.values()
    }
    if len(resolved_models) != 1 or not all(resolved_models):
        raise ValueError("Responses did not identify a single matching resolved model")

    languages = sorted({case["language"] for case in fixtures})
    return {
        "resolved_model": resolved_models.pop(),
        "predictions": predictions,
        "responses": responses,
        "scores": {
            name: {
                "overall": score_cases(fixtures, outputs),
                "by_language": {
                    language: score_cases(
                        [case for case in fixtures if case["language"] == language], outputs
                    )
                    for language in languages
                },
            }
            for name, outputs in predictions.items()
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="Use a supported pinned model identifier")
    parser.add_argument("--fixtures", type=Path, default=ROOT / "fixtures.json", help="JSON fixture set")
    parser.add_argument("--output", required=True, type=Path, help="New JSON report path")
    parser.add_argument("--max-output-tokens", type=int, default=2048)
    args = parser.parse_args()
    if args.max_output_tokens < 16:
        parser.error("--max-output-tokens must be at least 16")
    if args.output.exists() or not args.output.parent.is_dir():
        parser.error("--output must be a new file in an existing folder")
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        parser.error("set OPENAI_API_KEY in your environment")

    filenames = ("baseline.md", "candidate.md", "score.py", "run_comparison.py")
    source = {name: (ROOT / name).read_bytes() for name in filenames}
    source["fixtures"] = args.fixtures.read_bytes()
    fixtures = json.loads(source["fixtures"])
    prompts = {name: source[f"{name}.md"].decode("utf-8") for name in ("baseline", "candidate")}
    started = datetime.now(timezone.utc)
    try:
        report = evaluate(fixtures, prompts, args.model, args.max_output_tokens, api_key)
    except (URLError, TimeoutError, ValueError) as exc:
        print(f"Evaluation stopped before a complete report was written: {exc}", file=sys.stderr)
        return 1
    report["run"] = {
        "started_at_utc": started.isoformat(),
        "finished_at_utc": datetime.now(timezone.utc).isoformat(),
        "endpoint": ENDPOINT,
        "requested_model": args.model,
        "max_output_tokens": args.max_output_tokens,
        "store": False,
        "fixture_file": args.fixtures.name,
        "fixture_count": len(fixtures),
        "requests": len(fixtures) * len(prompts),
        "sha256": {name: sha256(body).hexdigest() for name, body in source.items()},
    }
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(report, output, ensure_ascii=False, indent=2)
        output.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
