# Evaluation and release workflow

Prompt evaluation measures whether a specific prompt and model configuration satisfy a task on representative data. Record fixtures, expected behavior, observed output, and the conditions of the run.

## Build a small evaluation set

Start with normal inputs, missing or contradictory evidence, Arabic and mixed-language inputs, irrelevant text, and malformed source data. Include explicit expected abstentions. For agents, also test access denial, tool errors, and requests requiring a reviewer. Keep examples used in the prompt separate from the held-out cases used for final comparison.

| Check | How to measure it |
| --- | --- |
| Schema validity | Share of outputs accepted by the parser and schema validator |
| Extraction accuracy | Exact matches after documented normalization, with missing fields tracked separately |
| Citation correctness | Share of claims supported by the cited source version and page, reviewed on a defined sample |
| Abstention | Correct abstentions among questions labeled unanswerable, alongside misses on answerable questions |
| Tool behavior | Share of cases with the expected action and valid arguments, plus a count of unauthorized execution attempts |
| Operating cost | Input/output tokens and latency per request, reporting the median and tail latency with sample size |

## Compare a candidate with the baseline

1. Record the prompt revision, model identifier, runtime settings, fixture version, and evaluation commands.
2. Run baseline and candidate on identical fixtures. Repeat where output varies materially.
3. Use deterministic validators for contracts, calculations, and policy checks. Use calibrated human review for meaning, ambiguous citations, and language quality.
4. Review failure counts and examples by language, document layout and difficulty. Keep report rows for skipped and failed cases.
5. Set acceptance thresholds before judging the candidate. Treat unauthorized execution and missing approvals as release blockers for governed workflows.
6. Keep model or prompt rollback available. In staging, inspect scoped logs, latency, and error rates. Use fixture IDs or redacted traces to avoid storing unnecessary source data.

## Result record

| Field | Example entry |
| --- | --- |
| Fixture | nawa-quote-ar-missing-vat |
| Expected | VAT is null, missing VAT is flagged, other values retain page 2 |
| Observed | Pending model run |
| Configuration | Record prompt revision, model and settings after execution |
| Evidence | Add a sanitized run link or output after review |
| Outcome | Pending |

[Project testing evidence](https://github.com/shah-hussain-bangash/ai-testing-prompts) · [Applied examples](../examples/README.md)
