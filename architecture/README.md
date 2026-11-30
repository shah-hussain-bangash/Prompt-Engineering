# Enterprise prompt engineering architecture

**Reference workload:** NAWA accepts a synthetic Arabic or English supplier quotation, extracts financial fields with page-level evidence, validates them, and presents a draft for human review. The design also supports cited retrieval and read-only agent tools. This is a proposed architecture. The [delivery plan](delivery-and-evidence.md) identifies which implementation and evaluation evidence remains to be collected.

## 1. Business objective and scope

Reduce the time reviewers spend finding and transcribing quotation fields while retaining the original source and accountable approval. Begin with one procurement team, two test tenants, and synthetic English, Arabic, and mixed-language documents. The first deployment candidate covers quotation extraction, evidence review, and an audit trail. Extend to policy Q&A and read-only tools once extraction is reproducible. Business owners maintain approval rules and decide whether a draft is usable.

## 2. Runtime request flow

```mermaid
flowchart TD
    U["Analyst or reviewer"] --> A["API and identity check"]
    A --> Q["Persist job and source version"]
    Q --> W["Extract text or run OCR"]
    W --> C["Assemble authorized context"]
    P["Approved prompt registry"] --> C
    C --> M["Model gateway"]
    M --> V["Schema and evidence validation"]
    V -->|Valid draft| R["Reviewer workspace"]
    V -->|Missing or conflicting data| H["Needs review"]
    H --> R
    R --> D["Record decision and audit event"]
```

| Stage | Responsibility and failure behavior |
| --- | --- |
| Intake | Determine tenant, role, and document access from the authenticated session. Check accepted file types and configured limits. Store an immutable document version before queuing a job. Use an idempotency key scoped to the tenant and operation so a retry can return the existing job. |
| Text and OCR | Prefer a usable text layer. Run bounded OCR for scanned pages and retain page identifiers, source version, and OCR quality signals. A failed or unreadable page raises a review flag. |
| Context assembly | Keep application instructions separate from document text and tool output. Select only authorized pages or excerpts. Preserve source IDs and page numbers, track omissions, and bound input size. Policy Q&A uses retrieved excerpts from authorized versions. |
| Prompt resolution | Resolve the approved prompt version from a release manifest and bind it to the job. Include the matching schema, permitted tools, model identifier, and execution settings. A configuration change affects only newly created jobs. |
| Model gateway | Use schema-constrained responses where available. Apply input and output limits, timeouts, and bounded retries for transient model failures. Record attempts and usage. A failed provider call leaves a visible failed or retryable state. |
| Application validation | Check response schema, field types, and source references. Match quoted evidence to the pinned page text, normalize decimal values, and verify configured totals using decimal arithmetic. Flag missing, conflicting, or unsupported fields for review. |
| Reviewer workspace | Show the original page and extracted evidence side by side. Require an independent reviewer where policy calls for it. Bind the disposition to the draft version and evidence references. A changed draft requires a new review. |
| Audit and monitoring | Correlate intake, model attempts, validation, draft changes, and final decisions by trace ID. Record access-controlled metadata and metrics. Apply a defined retention policy to documents and traces. Exclude raw prompt text and documents from routine telemetry. |

### Request and data contracts

| Record | Minimum fields or obligations |
| --- | --- |
| Quotation job | Job ID, tenant, requester, source version, idempotency key, release ID, status, timestamps |
| Prompt release | Owner, prompt version, content digest, schema version, model identifier, runtime settings, tool policy version, evaluation run reference, approval status |
| Extraction draft | Draft ID and version, currency, subtotal, VAT, total, evidence per present field, review flags, validation outcome |
| Evidence reference | Source ID and immutable version, page, exact source text or verified span |
| Review decision | Draft version, reviewer, disposition, reason, policy version, evidence references, decision time |
| Trace event | Job and trace IDs, release ID, stage, outcome, duration, token usage when available, scoped reason code |

For a quotation with a subtotal and total but no printed VAT, return a null VAT field, cite the other values, and flag missing VAT. Arithmetic may show a difference. Only a separately labeled application calculation may describe that difference. The extraction field represents what the source actually printed.

### Trust boundaries and failure recovery

- **Tenant boundary.** Scope document retrieval, job reads, draft writes, and evidence links to tenant and role. Recheck access when a reviewer reopens a source or a worker uses protected data.
- **Model boundary.** A model response is a proposed extraction, answer, or tool call. Validate citations, tool arguments, and policy in application code. Treat instructions embedded in sources as content.
- **Tool boundary.** Allow only listed tools for the workflow. The initial NEXUS-style extension supports read-only lookup. Any future write requires its own authorization, approval, idempotency, and outcome reconciliation.
- **Delivery boundary.** Keep an extraction job tied to its original source and release. An intentional rerun gets a new job linked to the prior job. A late completion cannot overwrite a reviewed draft. Commit durable state and its audit record together, then acknowledge the queued work.
- **Availability boundary.** When the model provider fails or evidence is unavailable, preserve the original and offer reviewer handling or a controlled retry. A rollback applies to new jobs and keeps previous draft and review records traceable.

## 3. Prompt evaluation and release

```mermaid
flowchart TD
    F["Requirements and held-out fixtures"] --> E["Evaluate baseline and candidate"]
    E --> G{"Release criteria met?"}
    G -->|Needs revision| B["Review failures and revise"]
    B --> E
    G -->|Approved| S["Staging rollout"]
    S --> O["Monitor agreed signals"]
    O -->|Regression| P["Restore previous release"]
```

Version the instructions, examples, input contract, output schema, and tool policy. Compare changes using identical held-out fixtures and matched model settings. Record runtime settings, sample counts, and unresolved failures. Use named evaluation groups for English, Arabic, mixed-language, missing fields, conflicting totals, and access controls. Require review and a release decision before changing the approved version.

Use the [delivery and interview evidence plan](delivery-and-evidence.md) for metrics, operational checks, and presentation. The [evaluation guide](../docs/evaluation.md) provides the general methodology. The [requirements brief](../requirements/README.md) is the place to approve project-specific thresholds and access rules.

## 4. Staging deployment and operational ownership

Use a staging environment with synthetic data, a dedicated identity configuration, and separate secrets and storage. Start with one API service and one background worker. Scale workers from queue depth after measuring processing time and provider limits. Keep the application and prompt release independently versioned. These are suggested components and deployment boundaries.

| Component | Deployment and operating responsibility |
| --- | --- |
| Web app and API | Serve the analyst and reviewer workspace. Enforce identity and business permissions at the API. Own intake, job status, and review endpoints. |
| Worker and durable queue | Process OCR and inference asynchronously. Bound concurrent model calls. Route repeatedly failing jobs to a failed state for inspection. |
| Source and application stores | Keep source versions in private object storage. Store job state, draft versions, release references and audit events in a relational database. Exercise backups and restores with synthetic records. |
| Model gateway and prompt registry | Hold model access server-side and load approved release manifests. Track requests and budgets. Resolve the prior approved manifest during rollback. |
| Monitoring | Track stuck jobs, OCR failures, missing citations, unexpected review rates, inference latency and model usage. Assign an operator and an escalation path for each alert. |

The project owner approves scope and thresholds. The AI engineer updates the prompt and runs the evaluation. A reviewer approves the candidate, and the release owner records the rollout and rollback decision. During an incident, pause new deployments, identify affected release IDs, restore the previous approved release for new jobs, and review any affected drafts before reopening approval.
