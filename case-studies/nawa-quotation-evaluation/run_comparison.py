"""Run both NAWA prompts with OpenAI or local Ollama and score the outputs."""
import argparse
from datetime import datetime, timezone
from functools import partial
from hashlib import sha256
from http.client import HTTPConnection, HTTPException
import json
import os
from pathlib import Path
import sys
from urllib.error import URLError
from urllib.request import Request, urlopen

from score import FIELDS, FLAGS, score_cases


ENDPOINT = "https://api.openai.com/v1/responses"
OLLAMA_PORT = 11434
OLLAMA_ENDPOINT = f"http://127.0.0.1:{OLLAMA_PORT}/api/chat"
OLLAMA_OPTIONS = {"temperature": 0, "seed": 42}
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


def ollama_request(path, payload=None):
    # Use a direct loopback connection regardless of proxy configuration.
    conn = HTTPConnection("127.0.0.1", OLLAMA_PORT, timeout=180)
    try:
        if payload is None:
            conn.request("GET", path)
        else:
            conn.request("POST", path, json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                         {"Content-Type": "application/json"})
        with conn.getresponse() as response:
            if response.status != 200:
                raise ValueError(f"Ollama {path} returned HTTP {response.status}")
            return json.load(response)
    finally:
        conn.close()


def ollama_digest(model):
    for entry in ollama_request("/api/tags").get("models", []):
        if entry.get("name") == model and entry.get("digest") and entry.get("details", {}).get("format") == "gguf":
            return entry["digest"]
    raise ValueError(f"No locally installed GGUF model matches {model!r}; pass the exact installed tag")


def quotation_schema():
    fields = {}
    for field in FIELDS:
        pattern = r"^[A-Z]{3}$" if field == "currency" else r"^-?[0-9]+(\.[0-9]+)?$"
        fields[field] = {"anyOf": [
            {"type": "null"},
            {
                "type": "object",
                "properties": {
                    "value": {"type": "string", "pattern": pattern},
                    "page": {"type": "integer", "minimum": 1},
                    "quote": {"type": "string", "minLength": 1},
                },
                "required": ["value", "page", "quote"],
                "additionalProperties": False,
            },
        ]}
    return {
        "type": "object",
        "properties": {
            "fields": {"type": "object", "properties": fields, "required": list(FIELDS),
                       "additionalProperties": False},
            "needs_review": {"type": "array", "items": {"enum": sorted(FLAGS)}, "uniqueItems": True},
        },
        "required": ["fields", "needs_review"],
        "additionalProperties": False,
    }


def run_ollama(model, max_output_tokens, instructions, pages, *, schema=None):
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": instructions},
            {"role": "user", "content": json.dumps(pages, ensure_ascii=False)},
        ],
        "stream": False,
        "options": {**OLLAMA_OPTIONS, "num_predict": max_output_tokens},
    }
    if schema is not None:
        payload["format"] = schema
    return ollama_request("/api/chat", payload)


def extract_ollama(response):
    if response.get("done") is not True or response.get("done_reason") != "stop":
        return None
    return parse_prediction(response.get("message", {}).get("content"))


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
    return parse_prediction(text)


def parse_prediction(text):
    if not isinstance(text, str):
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def evaluate(fixtures, prompts, model, max_output_tokens, request, extract):
    predictions = {name: {} for name in prompts}
    responses = {name: {} for name in prompts}
    for index, case in enumerate(fixtures):
        # Alternate the order so neither prompt always runs first.
        order = list(prompts)
        if index % 2:
            order.reverse()
        for name in order:
            response = request(model, max_output_tokens, prompts[name], case["pages"])
            case_id = case["id"]
            responses[name][case_id] = response
            predictions[name][case_id] = extract(response)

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
    parser.add_argument("--provider", choices=("openai", "ollama"), default="openai")
    parser.add_argument("--ollama-schema", action="store_true", help="Constrain Ollama output to the quotation schema")
    parser.add_argument("--model", required=True, help="Use a supported pinned model identifier")
    parser.add_argument("--fixtures", type=Path, default=ROOT / "fixtures.json", help="JSON fixture set")
    parser.add_argument("--output", required=True, type=Path, help="New JSON report path")
    parser.add_argument("--max-output-tokens", type=int, default=2048)
    args = parser.parse_args()
    if args.ollama_schema and args.provider != "ollama":
        parser.error("--ollama-schema requires --provider ollama")
    if args.max_output_tokens < 16:
        parser.error("--max-output-tokens must be at least 16")
    if args.output.exists() or not args.output.parent.is_dir():
        parser.error("--output must be a new file in an existing folder")
    if args.provider == "openai":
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
        if args.provider == "ollama":
            digest = ollama_digest(args.model)
            schema = quotation_schema() if args.ollama_schema else None
            request = partial(run_ollama, schema=schema)
            report = evaluate(fixtures, prompts, args.model, args.max_output_tokens, request, extract_ollama)
            if report["resolved_model"] != args.model or ollama_digest(args.model) != digest:
                raise ValueError("The Ollama model changed during the comparison")
            provider_settings = {
                "endpoint": OLLAMA_ENDPOINT, "model_digest": digest, "stream": False,
                "sampling_options": {**OLLAMA_OPTIONS, "num_predict": args.max_output_tokens},
                "output_constraint": "quotation_json_schema" if schema else "none",
                "output_schema": schema,
            }
        else:
            report = evaluate(fixtures, prompts, args.model, args.max_output_tokens,
                              partial(run_request, api_key), extract_prediction)
            provider_settings = {"endpoint": ENDPOINT, "store": False}
    except (URLError, OSError, HTTPException, ValueError) as exc:
        print(f"Evaluation stopped before a complete report was written: {exc}", file=sys.stderr)
        return 1
    report["run"] = {
        "started_at_utc": started.isoformat(),
        "finished_at_utc": datetime.now(timezone.utc).isoformat(),
        "provider": args.provider,
        "requested_model": args.model,
        "max_output_tokens": args.max_output_tokens,
        **provider_settings,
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
