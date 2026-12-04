# Prompt Engineering

Practical prompt design for enterprise AI, covering bilingual document extraction, cited retrieval, governed tool calling, and analytics grounded in source data.

## Portfolio walkthrough

| Start here | What to look for |
| --- | --- |
| [Enterprise reference architecture](architecture/README.md) | Follow a bilingual quotation through runtime, human review, evaluation, and release |
| [NAWA prompt comparison](case-studies/nawa-quotation-evaluation/README.md) | Run two prompt versions on synthetic bilingual quotations and score saved responses |
| [Applied examples](examples/README.md) | Five synthetic examples inspired by NAWA, NEXUS AI Control, FinAgent, DataNexus, and Aviation Nexus |
| [Case study plan](case-studies/README.md) | The planned order of portfolio case studies and the evidence each study will need |
| [Evaluation and release workflow](docs/evaluation.md) | How to compare prompt revisions, score outcomes, and decide whether to release a candidate |
| [Recorded project test evidence](https://github.com/shah-hussain-bangash/ai-testing-prompts) | Historical verification records and CI receipts in the companion evidence repository |

The current examples show expected behavior. Case studies with recorded prompt comparison results will be linked here after evaluation.

## Build a case study

1. Capture the use case and success criteria in the [requirements brief](requirements/README.md).
2. Define the task, data, response contract, and failure behavior using the [design guide](docs/foundations.md).
3. Record the baseline, candidate, and evaluation in the [case study template](templates/case-study.md).
4. Follow the [evaluation workflow](docs/evaluation.md) and link the run evidence when it is available for public sharing.

## Try an example

Start with the [NAWA quotation pattern](examples/README.md#1-nawa--bilingual-quotation-extraction). Copy its instructions and synthetic input into your model interface, then compare the output to the expected fields and page evidence. Repeat with the VAT line removed. The expected response leaves VAT empty and requests review.
