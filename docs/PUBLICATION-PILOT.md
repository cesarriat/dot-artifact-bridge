# v0.7 alpha · Approved feedback events / Eventos de feedback aprobado

[English](#english) · [Español](#español)

## Español

El piloto privado une la revisión humana y el aviso al Dot. El Artifact propone un resumen sintético. Al aprobarlo con el comando de **esta versión**, SQLite guarda la publicación, el evento y las entregas para las suscripciones vigentes en la misma transacción. Si falla la cola, se revierte todo. El proceso de envío firma cada aviso después de confirmar la transacción. El Dot recibe proyecto, ID y secuencia y puede consultar el registro aprobado.

### Resultado en vivo · 16 de diciembre de 2026

El operador reportó una prueba privada con datos sintéticos. Al aprobar el resumen, el Bridge emitió un evento y el Dot informó el ID del evento, el registro y la secuencia 2 sin otro pedido.

**Fuente y alcance.** Informe del operador basado en la comparación que hizo Claude entre la respuesta del Dot y los registros locales. Código [7d8a2b4](https://github.com/cesarriat/dot-artifact-bridge/commit/7d8a2b48248ad678b623d22ab6fec70533b526a3), English Journey, SQLite y un espacio privado. Los identificadores abreviados permiten seguir el recorrido. Las bases, los registros originales y las credenciales quedan fuera de GitHub.

| Paso | Resultado observado por el operador |
|---|---|
| 1. Propuesta del Dot | El operador aprobó el paquete `27d302b0…` en su equipo. Se publicó con secuencia 1. |
| 2. Artifact de Claude | Leyó el paquete en vivo y envió el resumen `f4c3cc06…9ef53a`. Mientras estuvo pendiente hubo cero eventos. |
| 3. Revisión local | A las 00:40:43, el operador aprobó el resumen con `approve-notify`. El Bridge le asignó la secuencia 2. |
| 4. Entrega | Un evento `bridge.feedback.published`, ID `evt_40657c72…8c9f99`, llegó al primer intento, sin fallas. |
| 5. Respuesta | El Dot notificó por su cuenta. El ID del evento, el del resumen y la secuencia coincidieron con el registro local. |

La aprobación inició la entrega sin ejecutar un comando de emisión. Ningún agente aprobó registros. La captura de v0.6 documenta el ensayo anterior.

**Incidencias.** En esta sesión la suscripción duraba una hora. Una caída durante la renovación coincidió con su vencimiento y el operador informó que el Dot la renovó automáticamente. Hubo que volver a cargar el conector de Claude. Un caso de recuperación no demuestra disponibilidad continua.

**Cierre reportado.** El operador confirmó la revocación de la credencial administrativa y la eliminación del conector temporal. Según el informe de cierre, se eliminó la clave del consumidor y los registros indican que se detuvieron el servidor y ambos túneles. La revisión se basó en registros de cierre, sin inspección en vivo de procesos o puertos de Windows. La revocación externa se consigna por declaración del operador.

**Conservación.** El informe de integridad de v0.7 indica dos registros, dos publicaciones, un evento entregado y cero suscripciones vigentes. Las bases anteriores y los respaldos se conservaron en privado.

**Antes de reconectar.** Revisar la actividad de la organización y retirar las copias locales obsoletas de credenciales revocadas. El ensayo empleó permisos superiores a los previstos. Usar una credencial restringida para el túnel y otra independiente para el consumidor. La operación con privilegios mínimos queda pendiente.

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

**Live result reported on 2026-12-16, commit 7d8a2b4.** The operator reported a private synthetic run. Approving the summary triggered one event. The Dot reported the matching event ID, record ID and sequence 2 without another prompt. The Claude Artifact read pack 1 and submitted feedback. No event appeared while pending. The first delivery succeeded after local review. The table above preserves abbreviated identifiers from the operator’s comparison. Raw evidence was not independently audited. A one-hour subscription expired and recovered once, and the Claude connector required reloading. Least-privilege operation and sustained availability remain open.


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
