# NAWA source-evidence gate

The gate in [evidence_guard.py](evidence_guard.py) checks a proposed quotation value against the original page text. It accepts a field only if the model cites the exact full source line on the stated page, the line explicitly labels that field, and the printed value normalizes to the proposed value. Conflicting or unrecognized values go to human review. The gate works from source pages and predictions. Expected answers are used only by the replay scorer.

The application logic preserves source references and recalculates review flags. A `missing_<field>` flag means the field is absent from the validated draft. The separate reason identifies whether the source had no recognized label, the model omitted the value, the citation was unsupported, or the source was ambiguous. A total mismatch is flagged only when all three amount fields pass verification. The gate never calculates a substitute VAT amount from the other fields.

## Results from saved 1.5B responses

| Metric | Baseline raw | Baseline gated | Candidate raw | Candidate gated |
| --- | ---: | ---: | ---: | ---: |
| Exact field values | 53/63 | 19/63 | 58/63 | 26/63 |
| Exact source citations | 19/63 | 19/63 | 26/63 | 26/63 |
| Correct missing-field handling | 0/9 | 9/9 | 0/9 | 9/9 |
| Non-null proposals on genuinely absent fields | 6 | 0 | 6 | 0 |
| Exact review-flag set | 6/18 | 1/18 | 6/18 | 3/18 |

The gate preserved all exact citations and withheld exact values that lacked precise evidence. That reduced accepted field coverage. Exact review-flag scores also fell because unsupported proposals were flagged for review even when the source contained the field. The trade-off is less prefill and more manual review in exchange for requiring traceable values.

[Original live model run](https://github.com/shah-hussain-bangash/Prompt-Engineering/actions/runs/46545413933) · [Replay record](evidence/ollama-source-evidence-gate-20261201.json)

## Reproduce and test

From this folder, use `ollama-holdout.json` from the original workflow artifact and run:

```sh
python3 evidence_guard.py ollama-holdout.json --fixtures fixtures-holdout.json
python3 -m unittest -v test_evidence_guard
```

Nine synthetic unit tests passed. They cover Arabic numerals, a VAT amount inferred from totals, a wrong page or partial quotation, the wrong field label, a value mismatch, conflicting values, explicit zero VAT, arithmetic disagreement, and malformed input. The gate supports explicit Arabic and English text labels. It has no OCR or table layout analysis and has not been integrated into the NAWA portal. This replay reused a published benchmark after inspecting earlier failures. A separate blind evaluation is needed before a release decision.

## Multi-page regression checks

A local run on 1 December 2026 with Python 3.12.16 passed **15 tests** (nine existing unit tests and six new [multi-page regression cases](test_evidence_guard_multipage.py)). The new cases use scripted proposals and synthetic English, Arabic and mixed source text. They cover original page citations, Eastern Arabic digits, inconsistent totals across languages, repeated identical totals, unsafe inference from a table-like line, and unreadable currency labels. The relevant fields were either preserved at the actual cited page or withheld for review as expected.

```sh
python3 -m unittest -v test_evidence_guard test_evidence_guard_multipage
```

These checks exercise the standalone gate. A fresh blind model evaluation, scanned-layout evaluation and portal integration remain open.
