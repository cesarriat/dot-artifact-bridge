# Portable Bridge kit / Kit portable
[Bootstrap](../BOOTSTRAP.md) · [Download skill ZIP](dot-artifact-bridge.zip) · [Skill source](../skills/dot-artifact-bridge/SKILL.md) · [Apps Script](apps-script/Code.gs) · [Contract](../docs/SPEC.md)

## Connect Google Drive / Conectar Google Drive (required)
- ChatGPT: Plugins / Apps → Google Drive → Connect; [official instructions](https://help.openai.com/en/articles/10929079-google-drive-app-and-setup-in-chatgpt).
- Claude: + → Connectors → Google Sheets; [official instructions](https://support.claude.com/en/articles/10166901-use-google-workspace-connectors). Allow runtime connector access when asked.
- Both connected Google identities must have authorized access to the same restricted test Sheet. Test read and append separately in Dot and Artifact. A connected chat is not proof of runtime capabilities. If denied, check account/scopes; never broaden link permissions to fix it.
- Español: conectá Drive en ChatGPT y Sheets en Claude antes del bootstrap. Verificá lectura y escritura de cada entorno con la misma hoja privada. No necesitás MCP propio.

## Install / Instalar
1. Create a fresh restricted Google Sheet (no sensitive data). Extensions → Apps Script → replace blank Code.gs with [this script](apps-script/Code.gs). Save, run setup, authorize only the displayed scopes you accept, then reopen the sheet. It builds five tabs; it refuses conflicting headers. It does not modify sharing or install background triggers. No deploy is required. **A hosted copy-template with embedded script is not yet available.**
2. In Dot, paste: “Read and apply BOOTSTRAP.md from the supplied GitHub revision. You are Producer for english-journey, use this private test spreadsheet [URL]. Propose 10 original workplace phrasal verbs. Verify the append. Do not approve.” Supply the reviewed bootstrap text if link retrieval fails.
3. Human opens **Bridge → Stage pending inputs**, reviews the exact candidate in Review, selects its row, chooses **Approve selected Review row** and confirms. This validates references, hashes and allocates the sequence. Rejection is also available. Never just edit status.
4. In Claude, enable the uploaded skill (or paste bootstrap) and ask for a diagnostic duplicate of the Artifact as Consumer. Grant only the necessary connector access, test read and append, and verify. A skill is instructions, not automatic installation of connectors or proof of runtime support.
5. Finish ten exercises, permit a nonpersonal summary, verify Feedback. Stage and approve it. Ask Dot for a targeted new pack using the approved summary; review again. No new data is approved automatically. If restricted-file permissions fail, stop and diagnose; do not make the sheet link-editable.

## Progressive scaling
- Personal: existing Sheets/Drive connectors plus this local-in-sheet deterministic adapter; no new inference API or hosting cost assumed, subscription and Apps Script quotas apply.
- Shared team: reuse an authorized existing MCP where adequate; a hosted bridge can enforce separate principals and project scopes. Access to custom MCP varies with account and runtime.
- Product: independent REST ingestion, optional MCP for selected agent tools, authenticated backend, database, audit, rate limits, monitoring. No public deployment of the current localhost-only PoC.

Same candidate envelope and identity hash for supported records across Python and Apps Script. Google transport is not an authorization boundary: same-account spreadsheet editors can overwrite cells/code. No automatic reviewer authentication. Keep this test private; use separate authenticated roles in production. The adapter is deliberately stricter than Python about ASCII verb spelling and HTTPS ASCII hosts; unknown kinds fail closed. No concurrency guarantee against arbitrary direct sheet editors. Lock serializes script operations; publication recovers from a retry after a partial write by checking the ID. No automatic scheduling or deployment yet.

## Test status
Local Node validation and Python test vectors check canonical SHA-256/dedupe and summary references. Apps Script menu execution, Dot submission and human approval have passed a live restricted-Sheet test. Restricted Artifact import and pending summary were reported by the owner and both persisted rows independently verified. The adaptive loop also passed: approved summary → eight targeted and two new exercises → human approval → second Artifact import with a matching persisted receipt. Independent third-party reproduction still needs validation. Target setup time is 10–15 minutes, not a measured result.

## Español
Los cinco pasos anteriores son: crear una hoja restringida, pegar Code.gs y ejecutar setup; dar el bootstrap al Dot; revisar y aprobar mediante el menú Bridge; conectar una copia del Artifact; practicar y revisar el resumen para un próximo pack enfocado. No hay que desplegar un servidor. No abrir permisos por enlace ni tratar un hash como autenticación. Si falla el conector, informar el error. El ZIP de skill es opcional; el bootstrap pegado funciona como instrucciones portables, siempre que existan herramientas autorizadas.
