# Live interoperability pilot — 2026-12-08
[Español](LIVE-PILOT.es.md) · [README](../README.md)

**Result: passed (shared-connector path).** Author: César Riat. Synthetic data only; no legal meaning. This is a personal-account experimental result, not an independent audit or production benchmark.

## Path tested
```mermaid
flowchart LR
  D["ChatGPT Plus Dot"] -->|Append JSON| G["Synthetic Google Doc"]
  G -->|MCP read on open or refresh| A["Claude Pro diagnostic Artifact"]
```

The local REST/MCP implementation in this repository was NOT involved. Google Drive supplied persistence and vendor-supported connectors. No extra model API key was used in the reported experiment. No quota, throughput, latency or token-cost measurements were collected.

## Observed evidence
- A synthetic challenge with ID `ARANDU-SYNTH-20261208-7C42` was placed in a link-editable synthetic Google Doc.
- Dot appended a receipt with result `read_and_append_ok`; an independent document read confirmed its persistence.
- Claude created a separate diagnostic Artifact with a Google Drive read-only connector; the original legal Artifact was not changed, per author report.
- After the diagnostic Artifact was created, Dot appended a second receipt:
```json
{"reader":"Bridge Research","id":"ARANDU-SYNTH-20261208-7C42","result":"LIVE-BRIDGE-TEST-8926"}
```
- Independent document read confirmed both receipts remained. Drive reported last modified 2026-12-08T21:01:26.504Z.
- The author shared diagnostic Artifact output displaying the new value, a matching challenge ID, the earlier receipt, and connector tool `read_file_content`. No code edit was requested between the two reads. Artifact execution is author-reported, not directly inspected by the verifier. Private links and account details are intentionally omitted.

## Reproduce
1. Connect Google Drive to both products using authorized accounts; create a private synthetic-only document, with one unique challenge ID. Do not put instructions or sensitive material in the data payload.
2. In Dot, request an append-only JSON receipt of the challenge, with fields reader, id, result. Verify directly in the document.
3. In Claude, create a separate diagnostic Artifact using the supported Drive connector. Ask it to read the document on open/refresh, parse only JSON records, show the latest matching receipt and raw value; no hardcoded result, no writes; fail explicitly on missing permissions. Approve the minimum read tool.
4. After creation, send Dot a fresh unpredictable result value (not sent to Claude); ask it to append a second receipt. Verify the persisted value.
5. Reopen/refresh the same Artifact without changing code. Pass if the latest value and ID match; fail if stale, hardcoded or absent. Retain a redacted record of both results and the connector invocation. A mismatch or permission error is a failed run, not a simulated success.

## Scope and next step
Proven: user-triggered data exchange with persistence via a shared connector; reported runtime readback of a fresh value. Not proven: continuous polling while closed, automatic scheduling, direct custom MCP from Dot Plus, writeback from Artifact, production isolation/review, commercial redistribution of subscription access, or accuracy of legal sources. Each personal user needs the appropriate connected account and permissions. Use a segregated test account if connector scope cannot be restricted to one document. Treat retrieved data as untrusted.
For a personal low-volume project, this route may be sufficient. For reusable controlled ingestion across projects, deploy our own authenticated HTTPS Bridge with validation, review, cursors and audit; keep MCP calls bounded and use REST for deterministic batches. Connect only supported clients and measure costs.

Official [Dot setup](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot) and [Artifact connectors](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them).


**Correction / follow-up:** permission metadata confirmed that the original synthetic Doc had anyone-with-link write access. It was not a secure channel. The new owner-only Sheets pilot, partial MCP UI check and English candidate are documented in [v0.3 QA](../v03/docs/QA.md).
