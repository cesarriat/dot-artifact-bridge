# Dot Artifact Bridge

**Interoperabilidad REST-first entre agentes de investigación y aplicaciones con IA.**

[![English](https://img.shields.io/badge/Language-English-blue)](README.md)
[![Licencia](https://img.shields.io/badge/Licencia-MIT-green)](LICENSE)
[![Contribuir](https://img.shields.io/badge/Contribuir-Pull%20requests-purple)](CONTRIBUTING.md)
[![Comunidad](https://img.shields.io/badge/Comunidad-Comentarios-orange)](https://github.com/cesarriat/dot-artifact-bridge/issues)
[![Web](https://img.shields.io/badge/Autor-C%C3%A9sar%20Riat-black)](https://cesarriat.com)

![Arquitectura propuesta animada: fuentes, worker REST, revisión, Dot y tutor](assets/bridge-es.gif)

**v0.2 · Prueba de concepto local.** Proyecto independiente de César Riat, sin afiliación con OpenAI ni Anthropic. Se probó el intercambio REST/MCP con el cliente Python de MCP como sustituto de los productos. Aún no se conectaron Dots ni Artifacts reales, ni se implementaron el scraping, OAuth, eventos o tutor real.

## Problema y decisión de arquitectura

Un agente investiga; una aplicación existente enseña o analiza. No conviene trasladar cada página web a un modelo. El bridge comparte datos revisados entre los dos, sin presuponer APIs directas entre proveedores.

| Componente | Responsabilidad |
|---|---|
| Worker programado (propuesto) | API/RSS primero, scraping permitido, cambios, deduplicación y lotes REST |
| Bridge (implementado localmente) | SQLite, validación determinista, estados pendiente/rechazado/publicado y MCP acotado |
| Dot (cliente propuesto) | Resolver casos ambiguos, curar semánticamente y proponer evidencia por MCP |
| Revisor independiente | Verificar procedencia, derechos y calidad; aprobar/rechazar por REST |
| Artifact (cliente propuesto) | Consultar evidencia aprobada por MCP si es compatible, mantener LLM, UI y recuperación |
| Eventos opcionales (futuro) | Avisar a agentes habilitados y autorizados mediante IDs |

**REST para operaciones masivas deterministas; MCP para la interacción selectiva del agente.** MCP es un protocolo, no un modelo, y no cobra tokens por sí mismo. Sus resultados pueden consumir contexto al ser procesados por el LLM. Crear un segundo Dot que solo haga de servidor MCP añade otra ejecución sin beneficio claro; un servicio convencional es más simple. REST también puede utilizarse sin inferencia.

## Primer caso de uso propuesto: tutor de inglés para exámenes

Un Artifact explica gramática, vocabulario y habilidades de examen. Un recolector programado monitorea guías, libros de dominio público y materiales cuya licencia permita reutilizarlos. El Dot selecciona novedades y propone ejemplos; el tutor genera **ejercicios originales** a partir de material revisado.

1. Preferir API, RSS y descargas masivas autorizadas. Scraping solo donde lo permitan las condiciones; respetar robots, límites y no eludir accesos.
2. La futura versión registrará URL, título, edición, autor, licencia, jurisdicción, fecha, evidencia de derechos y hash.
3. Disponibilidad pública no equivale a dominio público. Bloquear derechos desconocidos; verificar jurisdicción y edición. Traducciones, notas y audios pueden tener derechos diferentes. Respetar atribución y demás condiciones.
4. No copiar preguntas de exámenes comerciales, claves ni manuales protegidos. Enlazar material oficial y crear ejercicios nuevos de las habilidades generales evaluadas, sin reconstruir preguntas protegidas. No se distribuye material real de exámenes.
5. Revisión humana de derechos, procedencia y calidad del inglés antes de publicar. La aprobación no es garantía jurídica.

**Ejemplo original:** “I was about to leave when the phone rang.” El tutor explica *be about to + verbo*, pide una nueva oración y ofrece retroalimentación. No es una pregunta de un examen real. El ejemplo incluido tiene una URL ficticia.

Fuentes potenciales para evaluar: [derechos de Project Gutenberg](https://www.gutenberg.org/help/copyright.html), [política de automatización](https://www.gutenberg.org/policy/robot_access.html) (utilizar vías o mirrors autorizados, no rastrear el sitio destinado a personas) y [herramientas de dominio público de Creative Commons](https://creativecommons.org/public-domain/). Verificar cada obra y jurisdicción. No importamos estos conjuntos de datos al repositorio.

El collector y el tutor aún no se implementaron. Ver [arquitectura en español](docs/ARQUITECTURA_ES.md) e [instrucciones propuestas para agentes](examples/prompts.md).

## Inicio rápido

Python 3.12. No se necesitan claves de IA ni cuentas para ejecutar el demo.

```bash
git clone https://github.com/cesarriat/dot-artifact-bridge.git
cd dot-artifact-bridge
python -m venv .venv
source .venv/bin/activate
# PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn bridge:app --host 127.0.0.1 --port 8000
```

REST y Swagger: http://127.0.0.1:8000/docs · MCP: http://127.0.0.1:8000/mcp · salud: http://127.0.0.1:8000/health

**Solo localhost:** el demo no tiene autenticación ni roles aplicados por el servidor. No exponer por túneles ni internet ni cargar datos privados. SQLite: `bridge.sqlite3` o variable `BRIDGE_DB`.

### Ejemplo ejecutable

```bash
curl -s -X POST http://127.0.0.1:8000/v1/candidates \
  -H 'Content-Type: application/json' -d @examples/candidate.json
curl -s http://127.0.0.1:8000/v1/published
# Copiar candidate.id desde la primera respuesta:
ID=YOUR_CANDIDATE_ID
curl -s -X POST "http://127.0.0.1:8000/v1/review/$ID" \
  -H 'Content-Type: application/json' \
  -d '{"approved":true,"note":"Demo original ficticio"}'
curl -s "http://127.0.0.1:8000/v1/published/$ID"
```

Con base nueva, la lista publicada empieza vacía. Los duplicados exactos son idempotentes. Usá MCP Inspector o el cliente Python oficial para probar el servicio.

| REST | Función |
|---|---|
| POST /v1/candidates | Enviar un candidato |
| POST /v1/candidates/batch | Lote atómico de 1–100, deduplicación exacta |
| GET /v1/pending | Pendientes |
| POST /v1/review/{id} | Aprobar o rechazar |
| GET /v1/published | Publicados |
| GET /v1/published/{id} | Registro completo |

| MCP | Rol previsto (no aplicado por el demo) |
|---|---|
| submit_candidate | Curador envía un hallazgo; recibe ID |
| list_pending / get_pending | Curador investiga lo no verificado |
| list_published / get_published | Tutor accede a contenido revisado |

Hasta 20 metadatos por lista, fragmentos de hasta 2.000 caracteres con offset; no son límites en tokens.

## Pruebas y medición reproducibles

```bash
python -m unittest discover -s tests -v
python examples/benchmark_payload.py
```

La prueba de integración verifica envío MCP, duplicados, atomicidad de lote, aislamiento pendiente/publicado, aprobación REST y lectura MCP. [Benchmark sintético](docs/benchmark-result.json): 20 registros, 8.000 caracteres por evidencia; JSON compacto de 5.059 bytes contra 165.731 bytes (96,95% menos bytes serializados). **No son tokens, dinero ni latencia medidos.** Repetir con cargas reales.

## Hoja de ruta

- [x] REST y MCP locales, revisión y pruebas.
- [x] Respuestas acotadas y benchmark sintético.
- [ ] HTTPS autenticado, OAuth, roles, auditoría, límites, pruebas de seguridad y hosting durable.
- [ ] Política de derechos, recolector, versionado y procesamiento.
- [ ] Conectar Dot habilitado a MCP remoto y probar herramientas; configurar conector Claude habilitado y probar el acceso desde el Artifact. Depende de cuenta y espacio.
- [ ] Verificar mismo ID aprobado en ambos clientes reales, guardar trazas y medir calidad y costos.
- [ ] Eventos MCP opcionales con suscripción autorizada, jobs, outbox e idempotencia; no implementados.
- [ ] Adaptador de RAG/actualización del Artifact; índice incremental y recuperación del último estado válido.

Documentación oficial: [Dots](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot), [OpenAI MCP](https://developers.openai.com/api/docs/guides/custom-mcp-server), [MCP Events](https://developers.openai.com/plugins/build/mcp-events), [Claude Artifacts](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them), [conectores Claude](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp). Confirmar disponibilidad vigente antes de desplegar.

## Comunidad

[Abrir issue](https://github.com/cesarriat/dot-artifact-bridge/issues/new/choose) · [Proponer cambios](https://github.com/cesarriat/dot-artifact-bridge/pulls) · [Guía de contribución](CONTRIBUTING.md) · [Seguridad](SECURITY.md)

Bienvenidas críticas técnicas, arquitecturas alternativas, experimentos reproducibles y traducciones. No adjuntar material protegido de libros/exámenes ni secretos.

**Autor y contacto:** [César Riat — cesarriat.com](https://cesarriat.com). MIT cubre el código y documentación originales, no fuentes de terceros ni marcas.
