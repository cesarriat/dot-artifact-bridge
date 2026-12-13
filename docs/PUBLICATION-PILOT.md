# v0.7 alpha · Approved feedback events / Eventos de feedback aprobado

[English](#english) · [Español](#español)

## Español

El piloto privado une la revisión humana y el aviso al Dot. El Artifact propone un resumen sintético. Al aprobarlo con el comando de **esta versión**, SQLite guarda la publicación, el evento y las entregas para las suscripciones vigentes en la misma transacción. Si falla la cola, se revierte todo. El proceso de envío firma cada aviso después de confirmar la transacción. El Dot recibe proyecto, ID y secuencia y puede consultar el registro aprobado.

Probado localmente con un receptor simulado. Falta una entrega real iniciada por la aprobación. El aviso autónomo de v0.6 y el intercambio de v0.5 ya se verificaron por separado. No repetirlos.

### Windows

En una copia limpia del repositorio con Python 3.12, desde la raíz, ejecutar en CMD los comandos siguientes. No requieren credenciales ni abren túneles.

```bat
scripts\bridge-pilot.cmd setup
scripts\bridge-pilot.cmd test
scripts\bridge-pilot.cmd status
```

La carpeta nueva es `%LOCALAPPDATA%\DotArtifactBridge\pilot-v07`. Verificar antes del uso conectado que solo el operador tenga acceso. La base contiene secretos de suscripción. No subirla, compartirla ni usar datos reales.

Para la prueba conectada, aplicar los pasos de abajo. Para un paquete, usá `scripts\bridge-pilot.cmd approve ID`. Para la prueba conectada del resumen, usá **`scripts\bridge-pilot.cmd approve-notify ID`**. Leé el registro y confirmá con YES. Si hay cero o varias suscripciones activas al publicar, el resumen queda pendiente. Corregí la suscripción y retomá el mismo ID. Una entrega en cola todavía requiere confirmación del Dot. El comando anterior de v0.5 y el REST genérico no implementan esta integración.

## English

Windows operators can run the three commands above in CMD from the checkout root with Python 3.12. On Linux use a private virtual environment, install with `python -m pip install -e ".[test]"` and run `python -m pytest -q`. The equivalent of each wrapper action except consumer is `python -m dot_artifact_bridge.publication_pilot --directory PRIVATE_DIR ACTION [ID]`. Use a new owner-only directory and one worker. No access to real records or prior pilot databases is needed.

### Connected acceptance / Validación conectada

Reuse an existing pending synthetic summary in the dedicated v0.7 database when available. In that case skip steps 3 and 4. Keep the original v0.5 and v0.6 databases separate. Never open the generic demo server to the internet.

1. **Serve / Iniciar.** Run `scripts\bridge-pilot.cmd serve` in a dedicated terminal. Expose only loopback port 8767 path /mcp via a private workspace-scoped OpenAI tunnel using a restricted runtime credential. Never use an admin key. Never expose the review service. Set BRIDGE_EVENTS_CALLBACK_HOSTS only to an independently verified exact HTTPS host before starting. The default denies all. The owner observed `connectors.api.openai.com` via authenticated subscription traffic in v0.6 and checked DNS, TLS hostname and service response. This is historical evidence, not a permanent trust rule.
2. **Subscribe / Suscribir.** Refresh plugin discovery. Ask Dot to subscribe to `bridge.feedback.published` with `{"project":"english-journey"}`, read the approved record using get_demo_record on notification and report the event ID, record ID and sequence once. Verify one active subscription with status before review. Keep the receiver running.
3. **Propose / Proponer.** Ask Dot to call propose_demo_pack with a fresh synthetic BRIDGE- followed by 16 lowercase hex digits. Use pending, then approve ID locally. A pack must generate no feedback event.
4. **Consumer / Artifact.** Use the authenticated synthetic consumer from [the cross-vendor pilot](CROSS-VENDOR-PILOT.md) with the same new directory. On Windows use the consumer action in a separate terminal with a fresh BRIDGE_CLAUDE_TOKEN supplied securely through the environment. Elsewhere run `python -m dot_artifact_bridge.pilot_http --directory PRIVATE_DIR`. Restrict access to the intended consumer. Have the Artifact read the pack and submit fixed feedback once. Confirm no delivery while pending.
5. **Approve / Aprobar.** Run `scripts\bridge-pilot.cmd pending`, then `scripts\bridge-pilot.cmd approve-notify ID` for the selected summary. This checks for exactly one unexpired subscription inside the publication transaction. If it fails, correct the subscription and reuse the same pending ID. The original approve action still permits offline review. No emit command or new Dot prompt. Compare the spontaneous notification against status and the approved record. Only count a pass if they match. Clean up the subscription, temporary endpoint and credentials when finished. Never publish private logs.

### Limits / Límites

- Only the v0.7 review command connects publication to delivery. Use a dedicated directory. Do not mix with generic review, policy workers or legacy review commands.
- Single private workspace and synthetic English Journey fixtures. No remote approval. No public hosting, production OAuth or multi-tenant authorization.
- No replay for absent or expired subscriptions. Delivery retries up to five times with the same event ID. Receivers must deduplicate. In-flight cancellation can race delivery. A webhook acceptance does not prove a Dot reaction.
- The v0.7 pilot is included in the 0.9.0a1 package. The consumer retains its v0.5 adapter identity. No marketplace release.
