"""Keep only source-supported quotation fields and calculate review flags."""
import argparse
from collections import Counter
from decimal import Decimal, localcontext
import json
from pathlib import Path
import re
import unicodedata

from score import AMOUNT, CURRENCY, FIELDS, score_cases, valid_response

LABELS = {
    "currency": ("currency", "العملة"),
    "subtotal": ("subtotal", "net amount", "net amount before vat", "المبلغ قبل الضريبة",
                 "المبلغ الصافي", "الإجمالي قبل ضريبة القيمة المضافة"),
    "vat": ("vat", "vat charged", "vat amount", "قيمة الضريبة", "ضريبة القيمة المضافة"),
    "total": ("total", "grand total", "الإجمالي", "الإجمالي النهائي", "الإجمالي شامل الضريبة"),
}
FIELD_BY_LABEL = {label: field for field, labels in LABELS.items() for label in labels}
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٫٬", "01234567890123456789.,")
GROUPED_AMOUNT = re.compile(r"-?[0-9]{1,3}(?:,[0-9]{3})+(?:\.[0-9]+)?\Z")


def source_line(raw):
    """Interpret only explicit, supported field labels."""
    line = unicodedata.normalize("NFKC", raw).translate(DIGITS)
    label, sep, value = line.partition(":")
    field = FIELD_BY_LABEL.get(label.strip().casefold())
    if not sep or field is None:
        return None
    value = value.strip()
    if field == "currency":
        value = value.upper()
        return field, value if CURRENCY.fullmatch(value) else None
    if GROUPED_AMOUNT.fullmatch(value):
        value = value.replace(",", "")
    return field, value if len(value) <= 32 and AMOUNT.fullmatch(value) else None


def index_pages(pages):
    spans = {}
    values = {field: set() for field in FIELDS}
    for page in pages:
        number, text = page["page"], page["text"]
        if type(number) is not int or number < 1 or number in spans or not isinstance(text, str):
            raise ValueError("Source requires unique positive page numbers and page text")
        spans[number] = {}
        for raw in text.splitlines():
            parsed = source_line(raw)
            if parsed is None:
                continue
            spans[number][raw] = parsed
            field, value = parsed
            values[field].add(value)
    if not spans:
        raise ValueError("Source has no pages")
    return spans, values


def field_reason(field, entry, spans, source_values):
    values = source_values[field]
    if not values:
        return "no_recognized_source_field"
    if len(values) > 1:
        return "conflicting_source_values"
    if values == {None}:
        return "unreadable_source_value"
    if entry is None:
        return "no_model_value"
    source = spans.get(entry["page"], {}).get(entry["quote"])
    if source is None:
        return "no_exact_cited_source_line"
    if source[0] != field:
        return "wrong_source_field"
    if source[1] != entry["value"]:
        return "source_value_mismatch"
    return None


def guard(pages, proposal):
    """Return a draft in the existing schema and a separate review reason map."""
    spans, source_values = index_pages(pages)
    fields = dict.fromkeys(FIELDS)
    withheld = {}
    if not valid_response(proposal):
        withheld = dict.fromkeys(FIELDS, "invalid_model_response")
    else:
        for field in FIELDS:
            entry = proposal["fields"][field]
            reason = field_reason(field, entry, spans, source_values)
            if reason is None:
                fields[field] = entry
            else:
                withheld[field] = reason

    flags = [f"missing_{field}" for field in FIELDS if field in withheld]
    amount_fields = ("subtotal", "vat", "total")
    if all(fields[field] is not None for field in amount_fields):
        subtotal, vat, total = (Decimal(fields[field]["value"]) for field in amount_fields)
        with localcontext() as context:
            context.prec = 80
            if subtotal + vat != total:
                flags.append("inconsistent_total")
    return {"fields": fields, "needs_review": flags}, withheld


def replay(fixtures, saved_predictions):
    result = {}
    ids = {item["id"] for item in fixtures}
    if not ids or len(ids) != len(fixtures):
        raise ValueError("Fixture IDs must be nonempty and unique")
    if not isinstance(saved_predictions, dict) or set(saved_predictions) != {"baseline", "candidate"}:
        raise ValueError("Expected predictions for both baseline and candidate")

    for prompt, proposals in saved_predictions.items():
        if not isinstance(proposals, dict) or set(proposals) != ids:
            raise ValueError(f"{prompt} predictions must match the fixture IDs")
        guarded = {}
        reasons = Counter()
        absent_fills = Counter()
        for case in fixtures:
            case_id = case["id"]
            proposal = proposals[case_id]
            draft, withheld = guard(case["pages"], proposal)
            guarded[case_id] = draft
            reasons.update(withheld.values())
            for field, value in case["expected"]["fields"].items():
                if value is None:
                    absent_fills["before"] += valid_response(proposal) and proposal["fields"][field] is not None
                    absent_fills["after"] += draft["fields"][field] is not None
        result[prompt] = {
            "before": score_cases(fixtures, proposals)["metrics_correct_out_of_expected"],
            "after": score_cases(fixtures, guarded)["metrics_correct_out_of_expected"],
            "non_null_values_on_absent_fields": {key: absent_fills[key] for key in ("before", "after")},
            "withheld_by_reason": dict(sorted(reasons.items())),
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("saved_report", type=Path, help="Runner JSON with the original predictions")
    parser.add_argument("--fixtures", type=Path, required=True)
    args = parser.parse_args()
    fixtures = json.loads(args.fixtures.read_text(encoding="utf-8"))
    report = json.loads(args.saved_report.read_text(encoding="utf-8"))
    print(json.dumps(replay(fixtures, report["predictions"]), indent=2))


if __name__ == "__main__":
    main()
