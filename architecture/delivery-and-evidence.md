# Delivery and interview evidence

This plan turns the [reference architecture](README.md) into a study that an interviewer can reproduce. The metrics below are proposed. Set thresholds in the approved requirements brief and publish results only after running the checks.

## Build and verify in order

| Phase | Deliverable | Evidence to retain |
| --- | --- | --- |
| 1. Define scope | One NAWA task, source fixtures, output schema, reviewer rules, and test criteria | Approved brief, fixture manifest, architecture decisions, and versioned baseline prompt |
| 2. Implement the narrow workflow | Quotation upload, page evidence, model extraction, deterministic validation, staged review, and trace events | One reproducible walkthrough from source to decision, including an Arabic quotation with a missing VAT line |
| 3. Compare versions | Baseline and candidate evaluated with the same model and held-out fixtures | Dated run results by language and scenario, failures, test commands, source revision, and release recommendation |
| 4. Release to staging | Deploy a versioned build with synthetic data, scoped identities, monitoring, and rollback | Build identifier, deployment record, scoped trace examples, and a measured rollback or worker recovery exercise |
| 5. Package the case study | Public-safe architecture, selected outputs, and operating evidence | A short walkthrough, results table, approval and recovery decisions, and a link from the public portfolio |

## What to measure

| Measure | Record |
| --- | --- |
| Field accuracy | Correct normalized field values divided by eligible labeled fields, grouped by language and layout. Report missing fields separately and disclose the normalization rules. |
| Citation correctness | Correct source version and page with evidence supporting the field, divided by all present fields requiring a citation. Count a missing citation as a failure. |
| Missing-value behavior | Correct null and review flag divided by labeled missing-field cases. Also record fields incorrectly inferred from arithmetic. |
| Review effectiveness | Reviewer corrections and elapsed review time compared with the same scripted manual task. Use comparable fixtures and describe the timing method. |
| Authorization and approval | Expected denials, actual outcomes, and audit events for cross-tenant reads and attempts to act without approval. Treat observed unauthorized access or execution as a release blocker. |
| Reliability and cost | Time from upload to a validated draft, with p50 and p95 and sample count. Record model usage per processed quotation, retries, failures, and how many jobs completed during recovery. |

Repeat runs where variation is material. Record the fixture split, test date, environment, exact application and prompt revisions, model identifier and settings. Use the same acceptance criteria for both versions. Link reviewed test evidence in [AI Testing Prompts](https://github.com/shah-hussain-bangash/ai-testing-prompts).

## Interview walkthrough

1. **Business problem.** Explain why an Arabic quotation with a missing VAT field creates a review risk.
2. **Design decision.** Show the app retaining the quotation, flagging VAT as missing, linking verified fields to the page, and routing the draft to an independent reviewer.
3. **Measured trade-off.** Show which cases improved with the revised prompt, which still failed, and the observed change in latency or usage.
4. **Operations.** Walk through the exact staged release, one controlled failure, the recovery time, and how old decisions remained traceable.

| Target role | Evidence to emphasize |
| --- | --- |
| Senior AI Engineer | Typed interfaces, synthetic fixtures, validation logic, regression tests, error handling, and reproducible runs |
| AI Solutions Architect | Scope, integration contracts, deployment topology, cost and latency trade-offs, and a clear rollout decision |
| Enterprise AI Architect | Isolation and approval boundaries, ownership of changes, release policy, audit evidence, and documented recovery |

The highest-value deliverable for this portfolio is one reference deployment with reviewable measurements. Document it with the [case study template](../templates/case-study.md). Label local runs, staging runs, and planned features explicitly.
