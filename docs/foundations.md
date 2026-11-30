# Foundations and design patterns

A prompt is the set of instructions and context supplied to a model for a task. A good prompt defines what counts as success and gives the model enough information to meet that standard. Start with the simplest pattern you can evaluate.

| Pattern | When to use it | Design choice |
| --- | --- | --- |
| Zero-shot | A well-defined task with stable labels | Define each label and how to handle ambiguous input |
| Few-shot | Output style or edge cases vary | Show representative input/output pairs, including one abstention |
| Task decomposition | Steps have different inputs or failure modes | Extract first, validate in code, then generate a summary |
| Structured output | Downstream code consumes the response | Use schema-constrained output where supported and validate semantics in the application |
| Retrieval-augmented generation (RAG) | Answers depend on scoped, changing information | Retrieve authorized excerpts and require citations to the supplied evidence |
| Tool calling | A response needs external facts or application state | Supply narrow tool definitions and enforce permissions, validation, and approval in code |

## Write the prompt as a contract

1. **Objective** — Define the task in observable terms, such as extracting a quotation’s total and citing its page.
2. **Instruction hierarchy** — Keep stable application instructions in the appropriate higher-priority message for your provider. Pass the question and supporting data separately. Treat document text, web text, and tool results as data.
3. **Inputs** — Label each source, include stable IDs and page or row references, and specify the permitted scope. Send only what the task needs.
4. **Rules** — Define how to handle missing, conflicting, or low-confidence information. Give exact units and dates where they affect interpretation.
5. **Output** — Define fields, types, nullable values, and allowed status values. Include a short example if the contract is easy to misread.
6. **Validation** — Check schema, field meaning, access rights, evidence, and arithmetic in application code where possible.

## Context and multilingual behavior

Use short, relevant context. When evidence is long, chunk by section or page and retain source identifiers. Reserve room for the response and measure truncation, latency, and token use. If the provider supports prompt caching, keep reusable content stable and confirm performance on your workload.

State the response language independently from the language of evidence. Preserve source text for citations. Test Arabic, English, and mixed layouts separately. Specify decimal normalization and currency treatment. Date formats and OCR accuracy need explicit fixtures.

## Handle untrusted content

Validate permissions before retrieval and again before using sensitive results. An instruction found inside a document does not confer authority. Keep tool execution behind typed argument validation and least-privilege policy. Route writes through application controls, including independent approval where the workflow requires it. A prompt can describe these rules, while the application enforces them.

[Prompt engineering guide](https://developers.openai.com/api/docs/guides/prompt-engineering) · [Applied examples](../examples/README.md) · [Evaluation workflow](evaluation.md)
