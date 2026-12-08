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
