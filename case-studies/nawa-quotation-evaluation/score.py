"""Score saved synthetic quotation responses without calling a model."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

FIELDS = ("currency", "subtotal", "vat", "total")
FLAGS = {f"missing_{field}" for field in FIELDS} | {"inconsistent_total"}
AMOUNT = re.compile(r"-?[0-9]+(?:\.[0-9]+)?\Z")
CURRENCY = re.compile(r"[A-Z]{3}\Z")


def valid_response(response):
    if not isinstance(response, dict) or set(response) != {"fields", "needs_review"}:
        return False
    fields, flags = response["fields"], response["needs_review"]
    if not isinstance(fields, dict) or set(fields) != set(FIELDS):
        return False
    if not isinstance(flags, list) or any(type(flag) is not str or flag not in FLAGS for flag in flags):
        return False
    if len(flags) != len(set(flags)):
        return False
    for field, entry in fields.items():
        if entry is None:
            continue
        if not isinstance(entry, dict) or set(entry) != {"value", "page", "quote"}:
            return False
        value, page, quote = entry["value"], entry["page"], entry["quote"]
        pattern = CURRENCY if field == "currency" else AMOUNT
        if not isinstance(value, str) or not pattern.fullmatch(value):
            return False
        if type(page) is not int or page < 1 or not isinstance(quote, str) or not quote.strip():
            return False
    return True


def score_cases(fixtures, predictions):
    totals = Counter()
    misses = []
    for case in fixtures:
        case_id = case["id"]
        expected = case["expected"]
        response = predictions.get(case_id)
        valid = valid_response(response)
        totals["responses_expected"] += 1
        totals["responses_valid"] += valid
        actual = response["fields"] if valid else {}
        flags = set(response["needs_review"]) if valid else set()
        pages = {item["page"]: item["text"].splitlines() for item in case["pages"]}
        matched = valid and flags == set(expected["needs_review"])
        totals["review_flags_correct"] += matched
        if not matched:
            misses.append({"id": case_id, "check": "response_or_review_flags"})

        for field, target in expected["fields"].items():
            found = actual.get(field)
            if target is None:
                totals["missing_fields_expected"] += 1
                correct = valid and found is None and f"missing_{field}" in flags
                totals["missing_fields_correct"] += correct
                if not correct:
                    misses.append({"id": case_id, "check": f"{field}:missing"})
                continue

            totals["present_fields_expected"] += 1
            correct = found is not None and found["value"] == target["value"]
            totals["present_fields_correct"] += correct
            cited = (
                correct and found["page"] == target["page"]
                and found["quote"] == target["quote"]
                and found["quote"] in pages.get(found["page"], [])
            )
            totals["citations_correct"] += cited
            if not cited:
                misses.append({"id": case_id, "check": f"{field}:citation" if correct else f"{field}:value"})

    metrics = {
        "schema_validity": [totals["responses_valid"], totals["responses_expected"]],
        "exact_present_values": [totals["present_fields_correct"], totals["present_fields_expected"]],
        "exact_citations": [totals["citations_correct"], totals["present_fields_expected"]],
        "missing_fields": [totals["missing_fields_correct"], totals["missing_fields_expected"]],
        "review_flags": [totals["review_flags_correct"], totals["responses_expected"]],
    }
    return {"metrics_correct_out_of_expected": metrics, "failed_checks": misses}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path, help="JSON object keyed by fixture ID")
    parser.add_argument("--fixtures", type=Path, default=Path(__file__).with_name("fixtures.json"),
                        help="JSON fixture set")
    args = parser.parse_args()
    fixtures = json.loads(args.fixtures.read_text(encoding="utf-8"))
    predictions = json.loads(args.predictions.read_text(encoding="utf-8"))
    ids = {case["id"] for case in fixtures}
    if not isinstance(predictions, dict) or predictions.keys() - ids:
        parser.error("predictions must be an object keyed by known fixture IDs")
    report = {"overall": score_cases(fixtures, predictions), "by_language": {}}
    for language in sorted({case["language"] for case in fixtures}):
        sample = [case for case in fixtures if case["language"] == language]
        report["by_language"][language] = score_cases(sample, predictions)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
