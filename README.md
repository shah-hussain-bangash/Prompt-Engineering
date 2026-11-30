# Prompt Engineering

Practical prompt design for enterprise AI. Start with the foundations, try a synthetic project example, then measure its behavior before changing the prompt or model.

| Start here | What you’ll learn |
| --- | --- |
| [Foundations and design patterns](docs/foundations.md) | Instruction hierarchy, zero-shot and few-shot prompting, task decomposition, structured output, multilingual design, and context management |
| [Five applied prompt patterns](examples/README.md) | Document extraction, cited RAG, governed tool calls, investigation summaries, and grounded analytics |
| [Evaluation and release workflow](docs/evaluation.md) | Fixtures, rubrics, regression comparisons, prompt versions, operational controls, and rollback |

## Try an example

Start with the NAWA quotation pattern. Copy its instructions and synthetic input into your model interface, then compare the output to the expected fields and page evidence. Repeat the exercise with the VAT line removed. A correct response leaves VAT empty and requests review. Use synthetic data when experimenting with hosted tools.

The examples and expected outputs are teaching fixtures. No model evaluation results are claimed here. Visit [AI Testing Prompts](https://github.com/shah-hussain-bangash/ai-testing-prompts) for recorded project test evidence.
