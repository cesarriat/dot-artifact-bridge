# QA v0.3 experimental — 2026-12-08

## Local / Local
- 12 tests passed: contract validation, approval gate, rejection, dedupe, out-of-order review and cursor, rights, feedback reference, JSONL/row transport, invalid batch, synthetic legal fixture, shared service and real loopback HTTP/MCP with two Python clients. The v0.2.1 integration regression also passed (1 test).
- Command: from repository root, `cd v03 && python -m unittest discover -s tests -v`. Run legacy tests separately from root. No inference API keys. No production security audit.
- Local service: `cd v03 && python -m uvicorn service:app --host 127.0.0.1 --port 8000`. REST /v3/candidates, /v3/review/{id}?approved=true (trusted local operator only), /v3/published?project=english-journey; MCP /mcp exposes propose and published_metadata. Never expose this unauthenticated demo publicly.

## Live evidence / Evidencia en vivo
| Test | Result / Resultado | Evidence / Evidencia |
|---|---|---|
| Dot → Sheets | PASS | Random 96-bit challenge read from Control and appended to Inbox; independent read exactly matched, original row preserved. |
| Dot → English pack | PASS (pending) | Second row contained 10 distinct original-claimed phrasal verbs and exercises; independent read, schema validation and local SQLite submission passed; zero approved records. Human content review pending. |
| QA synthetic feedback → Dot | PASS | Independent read matched second random challenge and feedback_read_ok; QA fixture was not emitted by Claude. |
| Custom MCP UI | PARTIAL | Account UI Plugins → Add → Add custom MCP server shows URL, tunnel and OAuth options. No server registered, no actual Dot call. |
| Artifact writes / imports | NOT TESTED | Claude diagnostic page requires sign-in in test browser. Existing legal Artifact untouched. |
| Actual Claude → Dot feedback | NOT TESTED | Synthetic return transport only. |
| Background scheduling | NOT TESTED | User-triggered requests only. |

Sheet permission metadata: shared=false, owner-only; no external sharing changed. Previous Docs pilot source was actually link-editable (anyone writer), so it was synthetic-only and not a secure/private channel. No private URLs, raw account identifiers or live workbook content published. Public example is separately authored. No paid inference API used for these tests; cost/quotas not benchmarked. Review and authentication are not implemented as security controls in same-account pilot.

## Próximo paso
El dueño aprueba o rechaza el paquete de inglés. Validar nuevamente contenido y hash antes de publicar, luego abrir Artifact de diagnóstico con su conector de Sheets; medir lectura y escritura con un desafío independiente. Si no soporta Sheets, probar documento de texto con JSONL. Probar MCP propio solo contra endpoint autenticado y restringido (o túnel oficial), nunca exponer la demo local. No atribuir resultados a Claude o al servidor si no participaron.
