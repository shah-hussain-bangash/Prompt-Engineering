# Applied prompt patterns

These synthetic examples illustrate design choices inspired by portfolio projects. Output examples are expected behaviors for evaluation. For integration, validate output with a real schema and pass input as a separate data message.

## 1. NAWA — bilingual quotation extraction

**Instructions**

    Extract currency, subtotal, VAT, and total from the supplied pages.
    For each value, return a decimal string or currency code and its page number.
    Use null for missing fields and list them in needs_review.
    Preserve the exact currency. Leave arithmetic validation to the application.

**Input** — Page 2: العملة AED، المبلغ قبل الضريبة 1000.00، ضريبة القيمة المضافة 50.00، الإجمالي 1050.00.

**Expected** — AED, 1000.00, 50.00, and 1050.00, each attached to page 2. If the VAT line is removed, VAT becomes null and needs_review includes VAT. A decimal validator separately checks that subtotal plus VAT equals total.

## 2. NAWA — grounded policy Q&A

**Instructions**

    Answer using only the supplied, authorized excerpts.
    Cite source ID, version, and page for every material claim.
    If the excerpts do not answer the question, return insufficient_evidence.
    Answer in the requested language. Keep source titles and IDs unchanged.

**Input** — Question: How long are draft requests retained? Source POL-07 v3, page 4: Draft requests expire after 30 days. A separate excerpt describes submitted requests.

**Expected** — Drafts expire after 30 days, citing POL-07 v3 p. 4. A question about archive retention without supporting evidence returns insufficient_evidence.

## 3. NEXUS AI Control — read-only tool selection

**Instructions**

    For a case status question, propose lookup_case with only the supplied case_id.
    Return no_action if the ID is missing. Accept status only from a successful tool response.
    If a case update is requested, return needs_review for application routing.

**Input** — Check the status of CASE-104.

**Expected** — A lookup_case proposal with case_id CASE-104. The application validates identity and access and executes only the approved read. An unavailable lookup is reported as unavailable. A status-change input yields needs_review and no automatic write.

## 4. FinAgent — evidence-linked investigation draft

**Instructions**

    Summarize factual observations for the reviewer using the supplied evidence IDs.
    Use separate fields for observations, open_questions, and next_review_steps.
    Make no determination about the person or account. Flag conflicting evidence.

**Input** — F-12 records two transfers on the same day. F-19 labels one of those records a reversal. The disposition field is empty.

**Expected** — Report both source statements, flag the net effect for reconciliation, and leave disposition to the reviewer.

## 5. DataNexus and Aviation Nexus — metric explanation

**Instructions**

    Explain the supplied metrics using the provided dataset window, units and denominator.
    If coverage is incomplete, state the gap. Describe changes without inferring causality.

**Input** — Demo data for January. Valid records 980 of 1,000. Delayed flights 120 of 800 eligible arrivals. One station has no valid coverage.

**Expected** — Report 98% valid records and 15% delays among eligible arrivals, identify the excluded station as a coverage gap, and avoid interpreting it as zero activity.

[Evaluate these patterns](../docs/evaluation.md)
