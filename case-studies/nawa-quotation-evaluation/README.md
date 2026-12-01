# NAWA quotation prompt evaluation

Compare [baseline v1](baseline.md) and [candidate v2](candidate.md) on 12 synthetic Arabic, English, and mixed-language quotations. The candidate explicitly distinguishes omitted VAT, printed zero VAT, and inconsistent totals. The package evaluates prompt behavior on transcribed text. OCR, document upload, and approval workflows are outside this run.

## Run both versions with the OpenAI API

With a locally configured `OPENAI_API_KEY`, choose a supported model snapshot and run:

```sh
python3 run_comparison.py --model YOUR_MODEL_SNAPSHOT --output comparison.json
```

With the practice set, the runner makes 24 API requests using the same settings and alternates which prompt goes first. Each request contains the prompt version and only the fixture’s page text. A complete report includes raw provider responses, parsed predictions, per-language scores, resolved model, UTC timestamps, and SHA-256 hashes of the inputs and scoring tools. Keep the report local until you review it for public sharing. The runner stops on request errors instead of recording a partial comparison as a complete run.

[OpenAI Responses API reference](https://developers.openai.com/api/reference/resources/responses/methods/create)

## Run both versions on a computer with Ollama

Start Ollama on its default loopback port and use an already installed local GGUF model tag from `ollama list`. For example, from this folder on Windows or macOS:

```sh
python run_comparison.py --provider ollama --model qwen2.5:0.5b --fixtures fixtures-holdout.json --output ollama-holdout.json
```

Both prompt versions use the same installed model, temperature 0, seed 42, and output token budget. The runner checks the model digest before and after the comparison and records it in the report. It uses Ollama’s loopback API and does not require an API key. Add `--ollama-schema` to test the fixed JSON output structure. The [published comparison](OLLAMA_HOLDOUT_RESULTS_20261201.md) records both modes. [Ollama chat API](https://docs.ollama.com/api/chat)

## Run the comparison manually

1. Use the same model, settings, and fixture revision for both versions. Start a new conversation per fixture. Send the prompt as instructions and pass only that fixture’s `pages` array as input. Keep the labels under `expected` out of the model input.
2. Save the responses for each version as a JSON object keyed by fixture ID. The response for each ID contains `fields` and `needs_review`. Save invalid responses as null so the scorer counts them as failures. Record the date, model identifier, settings, and source revision with the run.
3. From this folder, score the two files with Python 3 and compare the numerators and denominators.

```sh
python3 score.py baseline-outputs.json > baseline-report.json
python3 score.py candidate-outputs.json > candidate-report.json
```

Each metric prints `[correct, expected]`, overall and by language. Citation credit requires an exact value and printed evidence line from the labeled page. Values are strict strings, so formatting differences count as failures. Missing responses count as failures. Review flags are scored separately. The three missing-VAT cases test whether the model leaves VAT empty and requests review.

## Evaluate the frozen prompts on separate cases

The original [12 practice fixtures](fixtures.json) remain the default. The [18-case synthetic holdout](fixtures-holdout.json) adds alternate labels, distractor amounts, and missing-currency and missing-total cases. It was authored after both prompts were frozen at [evaluation revision `63e02f1`](https://github.com/shah-hussain-bangash/Prompt-Engineering/tree/63e02f11aad9e17058f0df68868ad2b6bdafd54f/case-studies/nawa-quotation-evaluation). Do not tune the prompts against these cases and then represent the same set as held out.

```sh
python3 run_comparison.py --model YOUR_MODEL_SNAPSHOT --fixtures fixtures-holdout.json --output holdout-comparison.json
python3 score.py saved-holdout-predictions.json --fixtures fixtures-holdout.json
```

The automated comparison makes 36 requests for this set. Keep the labels under `expected` out of model input. The holdout is an inspectable engineering benchmark with public labels and synthetic data. Agreement on release thresholds and a reviewed non-public set require separate work. Scorer checks use labeled responses. See the [live Ollama results and failure analysis](OLLAMA_HOLDOUT_RESULTS_20261201.md).
