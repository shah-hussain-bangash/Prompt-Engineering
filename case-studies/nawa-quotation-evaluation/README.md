# NAWA quotation prompt evaluation

Compare [baseline v1](baseline.md) and [candidate v2](candidate.md) on 12 synthetic Arabic, English, and mixed-language quotations. The candidate explicitly distinguishes omitted VAT, printed zero VAT, and inconsistent totals. The package evaluates prompt behavior on transcribed text. OCR, document upload, and approval workflows are outside this run.

## Run the comparison

1. Use the same model, settings, and fixture revision for both versions. Start a new conversation per fixture. Send the prompt as instructions and pass only that fixture’s `pages` array as input. Keep the labels under `expected` out of the model input.
2. Save the responses for each version as a JSON object keyed by fixture ID. The response for each ID contains `fields` and `needs_review`. Save invalid responses as null so the scorer counts them as failures. Record the date, model identifier, settings, and source revision with the run.
3. From this folder, score the two files with Python 3 and compare the numerators and denominators.

```sh
python3 score.py baseline-outputs.json > baseline-report.json
python3 score.py candidate-outputs.json > candidate-report.json
```

Each metric prints `[correct, expected]`, overall and by language. Citation credit requires an exact value and printed evidence line from the labeled page. Values are strict strings, so formatting differences count as failures. Missing responses count as failures. Review flags are scored separately. The three missing-VAT cases test whether the model leaves VAT empty and requests review.

The [fixtures](fixtures.json) are public and suitable for a practice comparison. For a release decision, freeze a separate held-out set before prompt changes and agree on the thresholds in the requirements brief. The fixture labels are expected answers. Model results are pending.
