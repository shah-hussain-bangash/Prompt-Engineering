# NAWA live Ollama holdout results

The 1 December 2026 evaluation compared the frozen baseline and candidate prompts on 18 synthetic quotations, six per language group. Each prompt generated a separate response per fixture in each run. The model, fixture, prompt and scorer hashes matched across runs. The second run added a JSON output schema after reviewing the first run's format failures.

| Run | Output mode | Schema-valid baseline | Schema-valid candidate |
| --- | --- | ---: | ---: |
| [First run](https://github.com/shah-hussain-bangash/Prompt-Engineering/actions/runs/46543756761) | Unconstrained chat | 0/18 | 0/18 |
| [Follow-up run](https://github.com/shah-hussain-bangash/Prompt-Engineering/actions/runs/46544427078) | JSON schema constraint | 18/18 | 17/18 |

In the first run all 36 responses started with Markdown fences, so the scorer did not accept them as raw JSON. Two baseline responses also reached the output length limit. The failed schema checks gave zero credit on the other strict metrics. In the follow-up, one candidate response reached the length limit.

## Follow-up metrics

| Metric | Baseline | Candidate |
| --- | ---: | ---: |
| Schema validity | 18/18 | 17/18 |
| Exact field values | 1/63 | 7/63 |
| Exact citations | 0/63 | 0/63 |
| Missing-field handling | 8/9 | 5/9 |
| Exact review flags | 0/18 | 0/18 |

| Language | Prompt | Valid schema | Exact fields | Exact citations | Missing fields handled | Exact review flags |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| English | baseline | 6/6 | 0/21 | 0/21 | 2/3 | 0/6 |
| English | candidate | 6/6 | 3/21 | 0/21 | 2/3 | 0/6 |
| Arabic | baseline | 6/6 | 1/21 | 0/21 | 3/3 | 0/6 |
| Arabic | candidate | 6/6 | 4/21 | 0/21 | 2/3 | 0/6 |
| Mixed | baseline | 6/6 | 0/21 | 0/21 | 3/3 | 0/6 |
| Mixed | candidate | 5/6 | 0/21 | 0/21 | 1/3 | 0/6 |

The candidate matched six more exact field values, but handled three fewer missing fields correctly. Neither prompt produced an exact source citation or a fully correct review-flag set. The schema constraint improved structural validity. The substantive errors still require attention before any use that relies on the extracted values or citations. This is a synthetic diagnostic run, and the follow-up reused the observed cases. It supplies no independent release or production acceptance result.

## Provenance and reproduction

- **Model** `qwen2.5:0.5b`, digest `a8b0c51577010a279d933d14c2a8ab4b268079d44c5c8830c0a93900f1827c67`.
- **Runtime** Ollama 0.40.19 with container image `ollama/ollama@sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4`.
- **Settings** temperature 0, seed 42 and an output budget of 512 tokens for both runs.
- **Inputs** 18 fixtures and 36 requests per run. Both runs supplied the page arrays to the model and kept expected labels in the scorer. [Frozen fixture set](fixtures-holdout.json)
- **Verification** Both evidence ZIP checksums matched GitHub's artifact records. Source hashes were reproduced from the workflow revisions and scores were recomputed from both sets of raw responses. [Aggregate run record](evidence/ollama-holdout-20261201.json)

Use the [benchmark instructions](README.md#run-both-versions-on-a-computer-with-ollama) for local reproduction and the exact revisions linked in the aggregate record for the workflow versions.

## Model size follow-up

The [1.5B comparison](OLLAMA_MODEL_SIZE_FOLLOWUP_20261201.md) measures the effect of changing the model while preserving the frozen prompts, schema, cases, and scoring. It improved exact extraction and citations and exposed a regression in missing-field handling.
