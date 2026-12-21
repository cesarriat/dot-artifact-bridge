# Evidence and QA / Evidencia y pruebas

<a id="projects-2026-12-20"></a>

## 2026-12-20 · Bridge Projects 0.1.5

Resultados informados por el operador. Dos proyectos en una instalación. El primer caso incluyó configuración inicial. El segundo reutilizó la instalación. Los tiempos son de conexión y las tareas tenían alcances distintos.

| Proyecto | Tiempo y mensajes | Resultado |
|---|---|---|
| Arandu Legal | 77 minutos, 15 mensajes | Un aviso aprobado, sin cambio necesario en el Artifact. Traslado diario configurado. |
| Outfit IA | Unos 22 minutos, 3 mensajes | Recepción exitosa. La captura muestra la propuesta ficticia de $1 en el buzón correcto, lista para revisión. El operador informó además una corrida programada sin errores. |

La prueba de $1 fue solicitada y terminó al llegar a revisión. No repetirla ni aprobarla para medir el sistema. Verificar en actividad ordinaria qué ejecución importa una novedad y cuándo el destino refleja una decisión humana. Una corrida sin novedades puede ser correcta.

**English summary.** The operator connected two projects to one installation. The requested synthetic $1 delivery test passed at the inbox. A separate scheduled run completed without reported errors. This evidence covers delivery for review. A scheduled transfer of a new item and its approved use at the destination remain separate observations.

## 2026-12-16 · [v0.7](PUBLICATION-PILOT.md)

The operator reported a private synthetic run. Approving the summary triggered one event. The Dot reported the matching event ID, record ID and sequence 2 without another prompt.

El operador reportó una prueba privada con datos sintéticos. Al aprobar el resumen, el Bridge emitió un evento y el Dot informó el ID del evento, el registro y la secuencia 2 sin otro pedido.

## Historical results

Original v0.3 record (historical commands are retained for reproducibility at the previous commit; current commands are in README).

# QA v0.3 experimental — 2026-12-08

## Local / Local
- 12 tests passed: contract validation, approval gate, rejection, dedupe, out-of-order review and cursor, rights, feedback reference, JSONL/row transport, invalid batch, synthetic legal fixture, shared service and real loopback HTTP/MCP with two Python clients. The v0.2.1 integration regression also passed (1 test).
- Command: from repository root, `cd v03 && python -m unittest discover -s tests -v`. Run legacy tests separately from root. No inference API keys. No production security audit.
- Local service: `cd v03 && python -m uvicorn service:app --host 127.0.0.1 --port 8000`. REST /v3/candidates, /v3/review/{id}?approved=true (trusted local operator only), /v3/published?project=english-journey; MCP /mcp exposes propose and published_metadata. Never expose this unauthenticated demo publicly.

## Live evidence / Evidencia en vivo
| Test | Result / Resultado | Evidence / Evidencia |
|---|---|---|
| Dot → Sheets | PASS | Random 96-bit challenge read from Control and appended to Inbox; independent read exactly matched, original row preserved. |
| Dot → English pack and review | PASS | Ten distinct original-claimed exercises; owner approved in Review B1; hash and exact reviewed items independently revalidated; locally approved and exported as publication_seq 1. |
| QA synthetic feedback → Dot | PASS | Independent read matched second random challenge and feedback_read_ok; QA fixture was not emitted by Claude. |
| Custom MCP UI | PARTIAL | Account UI Plugins → Add → Add custom MCP server shows URL, tunnel and OAuth options. No server registered, no actual Dot call. |
| Artifact writes / imports | PASS (owner-reported runtime; independently verified persisted receipt) | Artifact displayed 1 approved pack, 10 exercises, zero ignored rows. Runtime log reported get_values and append_values after retry; independent Sheets read matched fresh challenge and seq/count. |
| Actual Claude → Dot feedback | PASS | Dot read the real Artifact receipt and appended artifact_feedback_read_ok with the same challenge, count 10, seq 1; verified by independent Sheets read. |
| Background scheduling | NOT TESTED | User-triggered requests only. |

Initial Sheet permission metadata was owner-only. The owner enabled anyone-with-link writer access during troubleshooting; final metadata independently confirmed this. The owner reported tool errors before enabling it; successful retry followed. This is an observed workaround, not a universal connector requirement. Anyone holding the link can alter rows, so challenge/hash and actor labels are not proof of identity or integrity against other editors. Previous Docs pilot source was actually link-editable (anyone writer), so it was synthetic-only and not a secure/private channel. No private URLs, raw account identifiers or live workbook content published. Public example is separately authored. No paid inference API used for these tests; cost/quotas not benchmarked. Review and authentication are not implemented as security controls in same-account pilot.

## Próximo paso
Circuito English Journey finalizado: el operador leyó aprobación y validó hash, exportó registro y creó desafío aleatorio; Artifact leyó y escribió, Dot verificó el retorno. No se verificó un session_summary ni autonomía: todo fue iniciado por usuario/operador. Para reproducción, usar exclusivamente datos de prueba no sensibles; si los permisos restringidos fallan, confirmar autorización para habilitar edición por enlace temporalmente o usar identidades autorizadas. Nunca abrir datos sensibles ni producción. Probar MCP propio solo contra endpoint autenticado y restringido (o túnel oficial), nunca exponer la demo local. No atribuir resultados a Claude o al servidor si no participaron.

## 2026-12-08: live round-trip / ida y vuelta

```mermaid
sequenceDiagram
 participant D as Dot
 participant S as Google Sheets
 participant R as Local Bridge + human
 participant A as Claude Artifact
 D->>S: Submit original pack (pending)
 R->>S: Read, validate, human approval, publish seq 1
 A->>S: Read approved pack + fresh challenge
 A->>S: Append import receipt
 D->>S: Read and acknowledge receipt
 R->>S: Independent readback of both receipts
```

Redacted evidence: both receipt rows matched the same fresh 96-bit challenge, and both payloads were `{"exercises_imported":10,"publication_seq":1}`. The Artifact runtime log (shared by owner) reports two initial get_values errors and subsequent successful read/append/read; no direct access to Claude runtime logs or independently authenticated actor identity. No private workbook URL or live content included. No inference API key was used; not a production or unattended benchmark.

## Original Docs pilot (historical)

# Live interoperability pilot — 2026-12-08
[Historical Spanish version](https://github.com/cesarriat/dot-artifact-bridge/blob/bb968831edd4b0e3fce43332fe08dd1e80ce40fc/docs/LIVE-PILOT.es.md) · [README](../README.md)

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


**Correction / follow-up:** permission metadata confirmed that the original synthetic Doc had anyone-with-link write access. It was not a secure channel. The subsequent Sheets pilot (initially owner-only, later link-editable), partial MCP UI check and English candidate are documented in [v0.3 QA](#live-evidence--evidencia-en-vivo).

## v0.4 release-candidate QA — 2026-12-08

14 tests passed using `PYTHONPATH=src python -m unittest discover -s tests -v` on Python 3.12, including real loopback REST/MCP, atomic rollback on invalid cross-record reference, duplicate batch, pending isolation, and approved lookup. Editable package installation passed using installed dependencies (`pip install --no-build-isolation --no-deps -e .`); the offline demo passed. No new live vendor tests were performed. Docker image and GitHub-hosted CI are not verified by these local results. The manual no-code quickstart is a new reproduction guide, not a separately verified live run.

## Portable kit local tests — 2026-12-08

16 Python tests passed, 8 Python-generated SHA-256 vectors matched in Node (including Unicode and duplicate origins), negative tests for duplicate keys, invalid feedback reference, count and approval injection passed. Node simulates the Apps Script hashing API; no live Google runtime or permission test in this update. The live adaptive feedback loop and external reproduction are still pending. No sensitive data or private sheet URLs in kit.

## Restricted Sheets kit — 2026-12-08 Argentina / 2026-12-09 UTC
- Apps Script installed in a new test copy; Bridge menu appeared and staging an empty inbox returned zero added, zero invalid. An editor-side setup retry returned an unspecified error; the menu then executed successfully.
- The copy was temporarily link-editable during setup; access was restored to restricted before the Dot trial. Drive permission metadata independently showed only the owner, both before and after the submission/approval checks. No change to the historical pilot file.
- User-reported Dot submission was independently confirmed in Inbox: exact challenge matched Control B5, actor producer, receipt candidate_pending, ten distinct original-claimed B2 items and empty Published/Review before human approval.
- After the owner reported approving via Bridge, independent readback confirmed Review approved and Published sequence 1, matching ID/content_hash fields, ten items and reviewer label sheet-ui-operator. The label is not an authenticated principal. This is evidence of the interactive restricted producer path and Apps Script publication, not a production security audit.
- Artifact read/write on the restricted file, session_summary and targeted second pack are pending. Private links, challenge and live content omitted.

### Restricted consumer follow-up — 2026-12-08 Argentina / 2026-12-09 UTC
- Owner reported live Claude diagnostic Artifact import of the approved ten-item pack, browser-side SHA-256 verification and connector append/readback. Independent Google Sheets read confirmed exactly one import receipt and one pending session summary in Feedback, matching the same challenge and approved pack ID; publication sequence and count matched.
- At verification, permission metadata showed an owner and one explicitly authorized user writer, no anyone/domain permission. Restricted access, not owner-only at this stage. Actor labels are self-reported, not authenticated identity.
- Summary reported 0/10 with all ten distinct missed verbs matching the approved pack. It remains pending; no inference about actual learner proficiency, and no adaptive second pack demonstrated yet. The test record is not approval or proof of unattended execution. No private identifiers, live content or learner answers published.

### Closed adaptive loop on restricted Sheets — 2026-12-08 Argentina / 2026-12-09 UTC

**PASS — interactive, human-reviewed adaptive feedback.** A second practice session was used as a controlled test (not a measure of language proficiency). Independent connector reads verified the following persisted records and comparisons:

| Step | Evidence |
|---|---|
| Initial approved pack | Publication sequence 1; ten distinct original-claimed workplace English items. |
| Negative approval test | Dot reported stopping when Published lacked an approved session summary; readback corroborated its absence. No new candidate was observed at that point. |
| Human-approved feedback | Publication sequence 2; session_summary references pack 1, with two correct and eight missed verbs. The earlier zero-score test was not published. |
| Adaptive producer | One new pending candidate; the eight missed verbs all appeared, plus two verbs absent from pack 1. All ten exercise sentences and example sentences differed from pack 1. |
| Human approval | Apps Script Stage reported one valid candidate, zero invalid; human approved and Published sequence 3 contained the follow-up pack. |
| Adaptive consumer | Owner reported the Artifact displayed sequence 3, ten exercises and browser SHA-256 verification. Independent Sheets read matched the persisted artifact_import_ok receipt to the exact challenge, sequence 3, full approved pack ID and count ten. |
| Access | Final Drive metadata: one user owner and one explicitly authorized user writer; no anyone or domain permission. |

Español: se verificó la ida y vuelta adaptativa con hoja restringida, aprobación humana, ocho refuerzos, dos verbos nuevos y cero frases repetidas frente al primer paquete. El segundo recibo del Artifact coincidió con la publicación. No se publican identificadores privados ni respuestas del alumno.

No extra model inference API key or public server was used. Runtime actions are reported by the owner and corroborated by direct persistent-data reads; actor labels and SHA-256 are not identity authentication. User-triggered operations only; no claim of autonomous scheduling, educational efficacy, production security, cost savings or independent third-party reproduction. The repository's local REST/MCP server did not participate in this Sheets run. No private sheet URL, challenge, record ID or live exercise content is included here.
