# NAWA model size comparison

On 1 December 2026, both frozen NAWA prompts ran on `qwen2.5:1.5b` using the same 18 synthetic documents, scorer, JSON schema, sampling settings, and Ollama container as the earlier `qwen2.5:0.5b` schema-constrained run. I reproduced the score calculations from raw workflow artifacts and verified that the prompt, fixture and scorer hashes matched.

## Overall comparison

| Metric | 0.5B baseline | 0.5B candidate | 1.5B baseline | 1.5B candidate |
| --- | ---: | ---: | ---: | ---: |
| Schema validity | 18/18 | 17/18 | 18/18 | 18/18 |
| Exact field values | 1/63 | 7/63 | 53/63 | 58/63 |
| Exact source citations | 0/63 | 0/63 | 19/63 | 26/63 |
| Missing-field handling | 8/9 | 5/9 | 0/9 | 0/9 |
| Exact review flags | 0/18 | 0/18 | 6/18 | 6/18 |

The 1.5B candidate improved exact field values and source citations across the full set. It still met the exact citation criterion on only 26 of 63 eligible present fields. Both 1.5B prompts filled six of the nine fields for which no value was present. They returned null for the other three, but neither prompt emitted the required missing-field flag for any of the nine. Each got zero credit on missing-field handling.

## 1.5B by language

| Language | Prompt | Valid schema | Exact fields | Exact citations | Missing fields handled | Exact review flags |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| English | baseline | 6/6 | 18/21 | 6/21 | 0/3 | 2/6 |
| English | candidate | 6/6 | 19/21 | 13/21 | 0/3 | 2/6 |
| Arabic | baseline | 6/6 | 17/21 | 5/21 | 0/3 | 2/6 |
| Arabic | candidate | 6/6 | 20/21 | 5/21 | 0/3 | 2/6 |
| Mixed | baseline | 6/6 | 18/21 | 8/21 | 0/3 | 2/6 |
| Mixed | candidate | 6/6 | 19/21 | 8/21 | 0/3 | 2/6 |

This is a diagnostic comparison using the same public synthetic cases after earlier results were available. The larger model improved extraction at the cost of worse abstention on absent values. The reported results do not establish an acceptance threshold or authorize use with real quotations. A next candidate should validate original evidence and route absent or unsupported values for review, then be confirmed on separate held-out cases.

[Workflow and raw run artifact](https://github.com/shah-hussain-bangash/Prompt-Engineering/actions/runs/46545413933) · [Pinned evaluation revision](https://github.com/shah-hussain-bangash/Prompt-Engineering/tree/af92c8ff462eb52425ac546697107c1435cfe8a3) · [Aggregate run record](evidence/ollama-model-size-20261201.json) · [Earlier prompt study](OLLAMA_HOLDOUT_RESULTS_20261201.md)

## Source-evidence follow-up

The [evidence gate replay](EVIDENCE_GUARD_20261201.md) checks each proposal against its literal source before accepting it. On the recorded 1.5B responses, it blocked all invented values for absent fields and preserved the exact citations, with less accepted field coverage.
