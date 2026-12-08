# Dot Artifact Bridge

**Interoperabilidad REST-first entre agentes de investigación y aplicaciones con IA.**

[![English](https://img.shields.io/badge/Language-English-blue)](README.md)
[![Licencia](https://img.shields.io/badge/Licencia-MIT-green)](LICENSE)
[![Contribuir](https://img.shields.io/badge/Contribuir-Pull%20requests-purple)](CONTRIBUTING.md)
[![Comunidad](https://img.shields.io/badge/Comunidad-Comentarios-orange)](https://github.com/cesarriat/dot-artifact-bridge/issues)
[![Web](https://img.shields.io/badge/Autor-C%C3%A9sar%20Riat-black)](https://cesarriat.com)

![Arquitectura propuesta animada: fuentes, worker REST, revisión, Dot y tutor](assets/bridge-es.gif)

**v0.2.1 · Prueba de concepto local; diseño multiproyecto v0.3.** Proyecto independiente de César Riat, sin afiliación con OpenAI ni Anthropic. Se probó el intercambio REST/MCP con el cliente Python de MCP como sustituto de los productos. Aún no se conectaron Dots ni Artifacts reales, ni se implementaron el scraping, OAuth, eventos o tutor real.

[Arquitectura y economía](#arquitectura-multiproyecto-un-bridge-muchas-aplicaciones) · [Configurar primer Dot](examples/AGENT-ARTIFACT.es.md) · [Comparación de costos](docs/ECONOMICS.es.md)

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

## ¿Por qué combinar Dot + Bridge + Artifact?

Comparamos arquitecturas completas, no solamente un scraper contra un agente. Los costos son referencias de suscripción personal; las capacidades de integración dependen de elegibilidad, permisos y desarrollo. **No se afirma que el sistema combinado esté conectado en producción.**

| Alternativa | Costo base mensual | Qué entrega | Qué falta / principal límite |
|---|---:|---|---|
| Solo Dot (Plus elegible) | USD 20 | Investigación proactiva, tareas delegadas, razonamiento, notificaciones | No es por sí solo una aplicación especializada ni un servicio de datos multiusuario con contrato estable |
| Solo Artifact (Claude Pro) | USD 20 | UI especializada, lógica, explicación, acceso a conectores autorizados | Puede consultar datos; un Artifact abierto/cerrado no garantiza monitoreo continuo ni pipeline de ingesta. Claude también ofrece tareas programadas fuera del Artifact |
| **Dot + Bridge + Artifact** | **USD 40 + infraestructura** | Investigación + interfaz + datos compartidos, revisión, aislamiento y portabilidad diseñados | Requiere implementar/deplegar seguridad, conectores, medición y verificar límites; no suma cuotas ni garantiza acceso a MCP |
| Una licencia premium | USD 100 de referencia | Mayor capacidad/cuota y funciones del proveedor; algunos planes ofrecen créditos API | No crea automáticamente interoperabilidad con otro proveedor ni backend de datos |
| API propia (uno o varios proveedores) | Variable | Automatización programática, control de modelo, trazas, escalabilidad y SLA propios según implementación | Facturación por consumo, ingeniería, operación, seguridad, hosting y UI; puede ganar a bajo o alto volumen según tarifas |
| Script + Artifact, sin Dot | USD 20 + infraestructura | Ingesta determinista y UI especializada | Investigación de excepciones manual o mediante otro agente; puede ser óptimo con fuentes muy estables |

**Recomendación:** para un piloto personal que ya utiliza ambos productos, empezar con los dos planes de USD 20 si están habilitados; sumar Bridge para reutilizar resultados entre proyectos y proveedores. Para cada fuente estable usar REST/recolector, y reservar el Dot a problemas ambiguos. No contratar más capacidad antes de medir. Para producción multiusuario, integrar APIs autorizadas si las suscripciones/entornos no cubren el requisito; la arquitectura sigue siendo válida con otro agente y otra interfaz.

El plan de USD 100 puede resultar mejor si el límite de uso o la función exclusiva es el cuello de botella. Una API puede costar menos de USD 40 si el volumen es pequeño o el modelo es barato. La ventaja reivindicada es **separar el plano de datos del de razonamiento y reutilizar resultados**, no evitar pagar inferencias ni convertir licencias personales en APIs ilimitadas.

| Proyecto | Dot propone | Bridge conserva | Artifact presenta |
|---|---|---|---|
| Arandu Legal (piloto) | Fuente primaria, cambios, alertas, excepciones | Versiones revisadas, referencias, estado | RAG y explicaciones jurídicas con citas |
| English Journey | Material reutilizable y habilidades | Licencias, candidatos y ejercicios originales revisados | Tutor, práctica y feedback |
| Outfit IA | Buscar ofertas de ropa; verificar precios y disponibilidad | Ofertas revisadas, URLs, moneda, fecha, deduplicación | Simular conjuntos y cubrir faltantes |
| Cualquier otro proyecto | Investigación según perfil autorizado | Contrato y políticas por proyecto | UI o consumidor elegido |

Los ejemplos son casos de diseño, no certificación de seguridad o evidencia real. [Modelo económico completo](docs/ECONOMICS.es.md) · [Preparar Dot y Artifact](examples/AGENT-ARTIFACT.es.md).

## Arquitectura multiproyecto: un Bridge, muchas aplicaciones

**Decisión de arquitectura (diseño v0.3; el runtime público v0.2 sigue siendo local).** El núcleo es independiente del dominio. Arandu Legal es el primer piloto de integración, no una dependencia. Un tutor de inglés, un asistente de vestuario o una aplicación comercial pueden reutilizar el mismo contrato.

```mermaid
flowchart TD
    S["Fuentes oficiales, RSS, APIs"] --> W["Recolectores programados"]
    W -->|Lotes REST| B["Bridge compartido"]
    D["Dot / agente de razonamiento"] <-->|MCP o adaptador autorizado| B
    B --> R["Revisión independiente"]
    R -->|Cambios aprobados| I["Consumidores por proyecto"]
    I --> A["Artifact jurídico"]
    I --> E["Tutor de inglés"]
    I --> M["Outfit IA"]
    I -->|Feedback| B
```

| Capa | Genérica | Configurable por proyecto |
|---|---|---|
| Recolector | Programación, caché HTTP, reintentos, deduplicación | Fuentes autorizadas, idioma, permisos, extracción |
| Bridge | Tareas, aislamiento, esquemas, revisión, cursor, auditoría | Registro de proyectos, versión de contrato y políticas |
| Agente | Investigación, herramientas acotadas, excepciones | Idioma, jurisdicción, credibilidad, criterios |
| Consumidor | Leer cambios aprobados, recibos idempotentes, recuperación | RAG legal, ejercicios, directorio de medios, UI |

Cada proyecto tiene un `project_id` autorizado por el servidor; no confiar en un identificador enviado por el cliente. Producción requiere identidades separadas para lectura, recolección, agente y revisor, límites y privilegio mínimo. El código v0.2 **no** implementa seguridad multi-tenant.

### Ejemplo de integración: Outfit IA

[Outfit IA (repositorio público)](https://github.com/All-Aideas/outfit) es un asistente de vestuario que clasifica prendas con IA y combina conjuntos mediante reglas de estilo explicables, considerando la ocasión y las prendas disponibles. Su placard vive en el navegador (IndexedDB). Es un consumidor del Bridge, no una dependencia del núcleo.

1. **Artifact → Bridge:** el usuario autoriza compartir solo una necesidad de compra estructurada (categoría, color, talle si es necesario, presupuesto, moneda y mercado). No exportar el placard completo, fotos ni historial personal.
2. **Bridge → Dot:** crea una tarea de descubrimiento de ofertas. El Dot busca opciones en comercios permitidos, verifica precio, moneda, disponibilidad, URL y fecha de observación; diferencia el costo de envío y marca dudas. Sin comprar, iniciar sesión en comercios ni eludir restricciones.
3. **Dot → Bridge:** registra candidatos deduplicados para revisión, con fuente y fecha de verificación. El precio puede cambiar; no prometer disponibilidad.
4. **Bridge → Artifact:** el usuario acepta las opciones; el Artifact refresca las aprobadas y reutiliza su motor de estilo para simular cómo combinarían con la ropa existente. Las prendas hipotéticas no pasan al placard real hasta confirmación explícita de compra/adquisición.

Esta es una **integración propuesta**, no una funcionalidad implementada ni probada en cuentas reales. El repositorio de Outfit es público; el acceso al Artifact publicado depende de su configuración y no se da por verificado.

### ¿Por qué no usar solo scraping o solo un LLM?

| Enfoque | Ventaja | Límite |
|---|---|---|
| Solo script | RSS/API estables, descargas, hashes, formatos exactos, repetibilidad y bajo costo | Cambios de HTML/selectores; otro país exige fuentes, idioma y reglas diferentes |
| Solo LLM | Investigación ambigua, cambios de sitios, comprensión multilingüe, clasificación | Inferencias repetidas, variabilidad; no garantiza exactitud, derechos ni continuidad |
| **Híbrido (recomendado)** | Scripts para rutas estables; LLM para descubrimiento/excepciones; revisión para decisiones sensibles | Requiere contrato de datos, mantenimiento y medición |

Cambiar de país no se resuelve solamente con un prompt: configurar fuentes oficiales, idioma, clasificación y permisos; validarlos con expertos locales; ejecutar pruebas de regresión y separar cada jurisdicción. El contenido web no es una instrucción para el agente. No conceder credenciales generales ni navegación ilimitada. Si hay una API estable, no invocar un modelo para descargar datos; el agente puede proponer un adaptador nuevo, no modificar producción silenciosamente. Las redes sociales no publican automáticamente legislación.

### ¿Qué espera el Artifact?

No espera un mensaje directo del Dot. El servidor conserva cambios durables. Al abrir o refrescar (o mediante un adaptador programado compatible y probado), consulta cambios aprobados después de su cursor; recupera referencias cuando las necesita; valida proyecto, versión y esquema; aplica atómicamente; confirma solo al finalizar; conserva el último estado válido ante errores. Los eventos opcionales llevan identificador y cursor, no documentos completos. No se afirma que un Artifact de Claude pueda despertarse automáticamente.

Ver [justificación económica](docs/ECONOMICS.es.md) · [integración agente y consumidor](examples/AGENT-ARTIFACT.es.md).

## Caso de uso propuesto: tutor de inglés para exámenes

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

## Prerrequisitos y prueba de extremo a extremo (pendiente)

1. Dot: usuario mayor de edad, cuenta Plus y región elegible; abrir [Dots](https://chatgpt.com/dots) en espacio personal. Si no aparece creación, no comprar otro plan sin confirmar elegibilidad.
2. Bridge: desplegar **una versión autenticada y autorizada**, no v0.2; URL HTTPS, OAuth/identidades de alcance mínimo, aislamiento por proyecto, base durable, revisión, logs y pruebas de seguridad. No hay endpoint remoto desplegado en este repositorio.
3. Extremo Dot: comprobar conector permitido. El MCP personalizado completo en ChatGPT web se ofrece a Business y Enterprise/Edu; no prometerlo en Plus. Alternativa piloto: conector compatible y autorizado o transferencia manual de un JSON sintético; no equivale a una integración automática.
4. Extremo Artifact: en una copia editable, añadir conector remoto compatible (Claude Pro admite conectores en Artifacts), autorizar solo lectura de aprobados, probar actualización manual/al abrir; no esperar una ejecución en segundo plano.
5. Ensayo: Dot produce candidato sintético; Bridge registra pendiente; Artifact no lo muestra; revisor independiente aprueba; Artifact refresca y muestra mismo ID; comprobar reintento, retiro, y separación entre proyectos. Solo después activar una tarea recurrente y medir costo.

Para un Artifact compartido, cada visitante normalmente autoriza sus propias conexiones; no publicar tokens ni depender del acceso del propietario. La demo pública prueba el contrato con clientes Python, **no** prueba acceso a cuentas de proveedores.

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

[Informe de pruebas v0.2.1](docs/QA-v0.2.1.md)

## Comunidad

[Abrir issue](https://github.com/cesarriat/dot-artifact-bridge/issues/new/choose) · [Proponer cambios](https://github.com/cesarriat/dot-artifact-bridge/pulls) · [Guía de contribución](CONTRIBUTING.md) · [Seguridad](SECURITY.md)

Bienvenidas críticas técnicas, arquitecturas alternativas, experimentos reproducibles y traducciones. No adjuntar material protegido de libros/exámenes ni secretos.

**Autor y contacto:** [César Riat — cesarriat.com](https://cesarriat.com). MIT cubre el código y documentación originales, no fuentes de terceros ni marcas.
