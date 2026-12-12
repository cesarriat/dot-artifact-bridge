# Dot Artifact Bridge

**v0.8 alfa · [Espacios privados y bandeja de revisión](docs/WORKSPACES.md)**

PostgreSQL separa las propuestas, decisiones y publicaciones de cada organización y proyecto. El panel permite aprobar o rechazar cada propuesta con una cuenta distinta de quien la envió. Para probarlo se necesita un emisor de tokens de prueba. El inicio de sesión guiado y el envío de eventos desde PostgreSQL siguen pendientes.

**El Dot ya recibió un aviso autónomo.** La nueva versión conecta la aprobación de un resumen con ese aviso. Pruebas locales aprobadas con receptor simulado. Falta verificar la entrega integrada en vivo.

[Probar v0.7 en Windows](docs/PUBLICATION-PILOT.md#español) · [Ver captura real v0.6](assets/evidence/dot-mcp-event-live-2026-12-11.webp) · [Pendientes](docs/DISTRIBUTION.md#next-milestones)

[![English](https://img.shields.io/badge/Language-English-blue)](README.md)
[![Licencia](https://img.shields.io/badge/Licencia-MIT-green)](LICENSE)
[![Contribuir](https://img.shields.io/badge/Contribuir-Pull%20requests-purple)](CONTRIBUTING.md)
[![Comunidad](https://img.shields.io/badge/Comunidad-Comentarios-orange)](https://github.com/cesarriat/dot-artifact-bridge/issues)
[![Web](https://img.shields.io/badge/Autor-C%C3%A9sar%20Riat-black)](https://cesarriat.com)

## Nuestra visión: un Bridge, dos ecosistemas de IA

**Framework open source de interoperabilidad entre agentes y aplicaciones de IA.** Un contrato y un backend; dos superficies de instalación. El objetivo es conectar agentes y aplicaciones existentes sin exigir conocimientos de infraestructura al usuario.

| Componente | Función |
|---|---|
| **Skill** | Enseña a la IA cómo utilizar el Bridge y seguir sus reglas. |
| **MCP** | Permite consultar información, enviar datos y ejecutar herramientas. |
| **REST** | Permite procesar datos masivamente sin necesitar un LLM para cada operación. |
| **Bridge** | Conserva los datos, valida, coordina y controla los permisos. |
| **Plugin o complemento** | Empaqueta las capacidades para que los usuarios puedan instalarlas fácilmente. |
| **MCP Events** | Permite activar procesos del Dot cuando sucede un evento compatible (piloto privado v0.6 en vivo verificado: webhook firmado y notificación autónoma). |

### Distribución pública — un backend, dos paquetes

```mermaid
flowchart LR
  D["ChatGPT / complemento Dot"] <-->|MCP + OAuth| B["Bridge"]
  A["Claude conector + skill / Artifact"] <-->|MCP + OAuth| B
  W["Worker determinista"] -->|Lotes REST| B
  B <-->|Revisión y auditoría| H["Revisor humano"]
  B -.->|MCP Events piloto verificado| D
```

| | OpenAI | Anthropic |
|---|---|---|
| Distribución | Plugin de ChatGPT/Codex | Plugin de Claude + conector MCP |
| Componentes | Skill + MCP | Skill + conector MCP |
| Infraestructura | Mismo backend Bridge | Mismo backend Bridge |
| Autenticación recomendada | OAuth por usuario, alcance mínimo | OAuth por usuario, alcance mínimo |
| Publicación | Enviar, revisar, publicar | Enviar conector y paquete, vincular fichas, revisar/publicar |

**Experiencia objetivo:** un solo enlace de inicio, dos instalaciones con autorizaciones independientes y una sola cuenta/proyecto privado del Bridge. En la edición alojada, el usuario no necesitará Python, túneles manuales ni hojas de cálculo. Conserva el control de los permisos de cada proveedor y la revisión humana. Siguen disponibles las alternativas personales y self-hosted.

El túnel privado y el adaptador temporal HTTPS con token del piloto **no** son un despliegue productivo ni una publicación en directorios oficiales. El servicio público requiere HTTPS estable, OAuth, aislamiento por proyecto, revisión/auditoría, almacenamiento durable y evaluación del editor. No construir dos backends distintos. [Roadmap de distribución](docs/DISTRIBUTION.md) · [Publicación OpenAI](https://developers.openai.com/plugins/deploy/submission) · [Portal de Claude](https://claude.ai/directory/manage) · [Documentación del directorio de Claude](https://claude.com/docs/directory/publish).

## Piloto en vivo — v0.6 (11/12/2026)

**El registro sintético ya circula por nuestro propio backend MCP, sin Google Sheets.** Se verificó Dot → túnel privado de OpenAI → SQLite → aprobación humana → lectura del Dot. Un conector HTTP autenticado permitió leer la misma publicación en Claude chat (resultado reportado por el autor, con controles locales). El autor luego reportó seis llamadas MCP originadas en el runtime de un Artifact privado, respaldadas por los contadores del servidor y un hash de feedback sintético coincidente. El feedback quedó inicialmente pendiente; el autor luego lo aprobó localmente. El Dot reportó la lectura y ChatGPT verificó independientemente mediante MCP list/get el mismo session_summary en publicación 2, con ID del paquete, verbo fallado y hash coincidentes. **El piloto MCP privado bidireccional está cerrado.** **Piloto autónomo v0.6: APROBADO.** En un experimento privado separado, se emitió un evento sintético local, OpenAI aceptó el webhook firmado en el primer intento y el Dot notificó el challenge exacto y el ID sin sondeo ni nuevo mensaje. El estado MCP y SHA-256 coincidieron independientemente. [Evidencia y limitaciones](docs/EVENT-PILOT.md). Conservamos el circuito adaptativo ya probado con Sheets.

![Captura real del Dot: suscripción y notificación autónoma de un evento](assets/evidence/dot-mcp-event-live-2026-12-11.webp)

*Captura real aportada por el autor, 11/12/2026 (Argentina). El desafío sintético ya utilizado y el ID coinciden con el SHA-256 y el recibo MCP verificados independientemente. No muestra credenciales ni endpoints privados.*

[Integración v0.7 implementada en el piloto local. Validación en vivo pendiente.](docs/PUBLICATION-PILOT.md)

[Bitácora de ingeniería](docs/ENGINEERING-LOG.md) · [Piloto entre proveedores](docs/CROSS-VENDOR-PILOT.md) · [Roadmap de distribución pública](docs/DISTRIBUTION.md) · [Skill de instalación (borrador)](distribution/skills/bridge-onboarding/SKILL.md)

## Demo en vivo: un profesor que se adapta a los resultados

El Dot propone diez ejercicios de inglés laboral; una persona los aprueba; Claude Artifact los importa, registra los resultados y devuelve un resumen. Tras la aprobación humana del resumen, el Dot genera ocho ejercicios de refuerzo y dos nuevos; Claude importa el segundo paquete aprobado. Este circuito interactivo se verificó el 8/12/2026 en Argentina (9/12 UTC), con Google Sheets restringido. No necesitó una API key adicional de inferencia ni un servidor público.

**[Kit con Google Sheets](kit/README.md)** · **[Ejecutar el servicio local](#inicio-rápido)** · [Evidencia del piloto](docs/EVIDENCE.md)

### Requisitos para Google Sheets (antes del bootstrap)

1. En ChatGPT, abrí **Plugins / Apps → Google Drive → Conectar**; iniciá sesión con la cuenta de Google propietaria o editora de la hoja de prueba. [Guía oficial](https://help.openai.com/es-419/articles/10929079-google-drive-app-and-setup-in-chatgpt).
2. En Claude, habilitá **+ → Connectors → Google Sheets** y autorizá la cuenta que accede al mismo archivo. [Guía oficial](https://support.claude.com/en/articles/10166901-use-google-workspace-connectors). Permití el conector en el Artifact cuando lo solicite.
3. Usá una hoja de prueba **restringida** y verificá que cada entorno pueda leer el desafío y agregar filas a su pestaña de entrada. Conectar el chat no demuestra que el Dot o el Artifact tengan las mismas herramientas. Si falla la escritura, revisá la cuenta, los permisos y la disponibilidad del entorno; informá el error. No hagas pública la hoja para sortear controles.

Este transporte personal no requiere un MCP propio ni una API key de inferencia.

## Kit portable — un contrato, múltiples transportes

**Arquitectura independiente del proveedor y del mecanismo de transporte.**
- Google Sheets para usuarios sin infraestructura.
- MCP existentes para aprovechar servicios desarrollados por terceros.
- REST para procesos deterministas y masivos.
- Bridge propio para necesidades avanzadas de control y gobernanza.

[Empezar con el kit](kit/README.md) · [Bootstrap copiable](BOOTSTRAP.md) · [Skill descargable](kit/dot-artifact-bridge.zip) · [Validador Apps Script](kit/apps-script/Code.gs)

El kit usa permisos restringidos y una aprobación humana explícita; no presume que un link instala conectores. El adaptador y los hashes se probaron localmente; ya se verificaron el menú Apps Script, la escritura del Dot en hoja restringida y la aprobación humana. También se verificaron las filas de recibo y resumen pendiente del Artifact en hoja restringida (ejecución reportada por el autor). El segundo paquete adaptativo ya fue generado e importado correctamente; falta la reproducción independiente. El piloto histórico probado utilizó otra configuración de permisos.

![Flujo de datos animado: Dot, Bridge y Artifact](assets/bridge-flow-es.gif)

**Kit v0.4 · protocolo v0.3 · REST-first, conectores como primer canal personal.** Proyecto independiente de César Riat, sin afiliación con OpenAI ni Anthropic. [Contrato](docs/SPEC.md#español) · [QA y evidencia en vivo](docs/EVIDENCE.md).

| Capacidad | Estado |
|---|---|
| Dot lee GitHub | ✅ Observado |
| Dot → Google Docs → Artifact diagnóstico | ✅ Escritura verificada; lectura del Artifact reportada por autor |
| Dot → Sheets → Artifact de inglés → Sheets → Dot | ✅ Ida y vuelta real: 10 ejercicios aprobados por humano, recibo y confirmación del Dot verificados |
| Dot → hoja restringida → aprobación humana Apps Script | ✅ 10 ejercicios, desafío coincidente, permisos de propietario y publicación aprobada verificados (8/12/2026 Argentina) |
| Hoja restringida → Claude Artifact → Feedback | ✅ Recibo y resumen pendiente de 10 ejercicios coinciden con el paquete y desafío; sin permisos públicos (ejecución reportada por autor) |
| Circuito adaptativo restringido: Artifact → Dot → Artifact | ✅ Resumen aprobado → 8/8 refuerzos + 2/2 nuevos, sin frases de ejercicio repetidas, segundo recibo coincidente |
| SQLite + REST/MCP v0.4 local (protocolo v0.3) | ✅ 16 pruebas; clientes Python, no productos reales |
| Dot → MCP propio → SQLite → aprobación → Dot | ✅ Piloto sintético privado; lectura directa con ID/seq 1 coincidentes |
| Claude chat → MCP HTTP autenticado → misma SQLite | ✅ Lectura en vivo reportada por autor; controles 401/404 |
| Claude Artifact → MCP propio → feedback SQLite | ✅ Runtime reportado: seis llamadas HTTP, resumen sintético pendiente, hash esperado, sin aprobación |
| Feedback aprobado del Artifact → Dot | ✅ Aprobación humana y lectura del Dot reportadas; MCP list/get independiente confirmó secuencia 2 y hash exacto |
| MCP Events | ✅ Una suscripción real privada, webhook aceptado y notificación autónoma verificados; seis pruebas offline |
| Automatización productiva de publicaciones, OAuth/aislamiento y distribución pública | ⏳ Pendiente |

No se usaron API keys de inferencia en los pilotos; cuotas de suscripción e infraestructura siguen aplicando. No hay endpoint productivo público. Los dos pilotos originales terminaron con edición por enlace, solo con datos de prueba no sensibles. El piloto de inglés funcionó tras habilitar edición por enlace; no es un canal productivo seguro. [Piloto original](docs/EVIDENCE.md). [Prueba local](#inicio-rápido).


[Arquitectura y economía](#arquitectura-multiproyecto-un-bridge-muchas-aplicaciones) · [Configurar primer Dot](quickstart-drive/README.es.md) · [Comparación de costos](docs/ARCHITECTURE.md#economic-rationale)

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
| Outfit IA | Buscar ofertas de ropa; verificar precios y disponibilidad | Ofertas revisadas, URLs, moneda, fecha, deduplicación | Simular conjuntos y cubrir faltantes |
| English Journey | Material reutilizable y habilidades | Licencias, candidatos y ejercicios originales revisados | Tutor, práctica y feedback |
| Plataforma de ventas sin documentación (potencial) | Descubrir esquema autorizado y validar mapeos | Diccionario, contratos y versiones | Consulta natural a SQL controlado |

Los ejemplos son casos de diseño, no certificación de seguridad o evidencia real. [Modelo económico completo](docs/ARCHITECTURE.md#economic-rationale) · [Preparar Dot y Artifact](quickstart-drive/README.es.md).

## Arquitectura multiproyecto: un Bridge, muchas aplicaciones

**Decisión de arquitectura (v0.4 experimental; servidor solo local).** El núcleo es independiente del dominio. Arandu Legal es el primer piloto sintético, no una dependencia; English Journey es el primer piloto de contenido real. Un tutor de inglés, un asistente de vestuario o una aplicación comercial pueden reutilizar el mismo contrato.

```mermaid
flowchart TD
    S["Fuentes oficiales, RSS, APIs"] --> W["Recolectores programados"]
    W -->|Lotes REST| B["Bridge compartido"]
    D["Dot / agente de razonamiento"] <-->|MCP o adaptador autorizado| B
    B --> R["Revisión independiente"]
    R -->|Cambios aprobados| I["Consumidores por proyecto"]
    I --> A["Artifact jurídico"]
    I --> M["Outfit IA"]
    I --> E["Tutor de inglés"]
    I --> Q["Consultas de ventas (potencial)"]
    I -->|Feedback| B
```

| Capa | Genérica | Configurable por proyecto |
|---|---|---|
| Recolector | Programación, caché HTTP, reintentos, deduplicación | Fuentes autorizadas, idioma, permisos, extracción |
| Bridge | Tareas, aislamiento, esquemas, revisión, cursor, auditoría | Registro de proyectos, versión de contrato y políticas |
| Agente | Investigación, herramientas acotadas, excepciones | Idioma, jurisdicción, credibilidad, criterios |
| Consumidor | Leer cambios aprobados, recibos idempotentes, recuperación | RAG legal, combinaciones, ejercicios, consultas |

Cada proyecto tiene un `project_id` autorizado por el servidor; no confiar en un identificador enviado por el cliente. Producción requiere identidades separadas para lectura, recolección, agente y revisor, límites y privilegio mínimo. El código actual **no** implementa seguridad multi-tenant.

### ¿Por qué no usar solo scraping o solo un LLM?

| Enfoque | Ventaja | Límite |
|---|---|---|
| Solo script | RSS/API estables, descargas, hashes, formatos exactos, repetibilidad y bajo costo | Cambios de HTML/selectores; otro país exige fuentes, idioma y reglas diferentes |
| Solo LLM | Investigación ambigua, cambios de sitios, comprensión multilingüe, clasificación | Inferencias repetidas, variabilidad; no garantiza exactitud, derechos ni continuidad |
| **Híbrido (recomendado)** | Scripts para rutas estables; LLM para descubrimiento/excepciones; revisión para decisiones sensibles | Requiere contrato de datos, mantenimiento y medición |

Cambiar de país no se resuelve solamente con un prompt: configurar fuentes oficiales, idioma, clasificación y permisos; validarlos con expertos locales; ejecutar pruebas de regresión y separar cada jurisdicción. El contenido web no es una instrucción para el agente. No conceder credenciales generales ni navegación ilimitada. Si hay una API estable, no invocar un modelo para descargar datos; el agente puede proponer un adaptador nuevo, no modificar producción silenciosamente. Las redes sociales no publican automáticamente legislación.

### ¿Qué espera el Artifact?

No espera un mensaje directo del Dot. El servidor conserva cambios durables. Al abrir o refrescar (o mediante un adaptador programado compatible y probado), consulta cambios aprobados después de su cursor; recupera referencias cuando las necesita; valida proyecto, versión y esquema; aplica atómicamente; confirma solo al finalizar; conserva el último estado válido ante errores. Los eventos opcionales llevan identificador y cursor, no documentos completos. No se afirma que un Artifact de Claude pueda despertarse automáticamente.

Ver [justificación económica](docs/ARCHITECTURE.md#economic-rationale) · [integración agente y consumidor](quickstart-drive/README.es.md).

## Casos de uso — de lo implementado a lo potencial

### 1. Arandu Legal — normativa de Paraguay (piloto principal)

Un monitor de fuentes oficiales detecta novedades o modificaciones. El Dot investiga excepciones, contrasta fuentes y propone candidatos con URL, identificador y fecha. El Bridge conserva versiones, estado de revisión y trazabilidad; el Artifact mantiene su conocimiento jurídico y consulta solo evidencia aprobada. Nunca se confunde una noticia, proyecto de ley o publicación social con una norma vigente. Se requiere validación jurídica humana.

**Ejemplo:** una fuente oficial cambia su estructura; el Dot identifica la página alternativa y propone un candidato, el revisor comprueba la fuente y el Artifact incorpora el cambio aprobado en una actualización posterior. El dato ficticio `DEMO-ARANDU-001` sirve para probar el circuito, no es legislación real. [Guía del piloto](quickstart-drive/README.es.md).

### 2. Outfit IA — recomendaciones y ofertas

[Outfit IA (repositorio público)](https://github.com/All-Aideas/outfit) es un asistente de vestuario que clasifica prendas con IA y combina conjuntos mediante reglas de estilo explicables, considerando la ocasión y las prendas disponibles. Su placard vive en el navegador (IndexedDB). Es un consumidor del Bridge, no una dependencia del núcleo.

1. **Artifact → Bridge:** el usuario autoriza compartir solo una necesidad de compra estructurada (categoría, color, talle si es necesario, presupuesto, moneda y mercado). No exportar el placard completo, fotos ni historial personal.
2. **Bridge → Dot:** crea una tarea de descubrimiento de ofertas. El Dot busca opciones en comercios permitidos, verifica precio, moneda, disponibilidad, URL y fecha de observación; diferencia el costo de envío y marca dudas. Sin comprar, iniciar sesión en comercios ni eludir restricciones.
3. **Dot → Bridge:** registra candidatos deduplicados para revisión, con fuente y fecha de verificación. El precio puede cambiar; no prometer disponibilidad.
4. **Bridge → Artifact:** el usuario acepta las opciones; el Artifact refresca las aprobadas y reutiliza su motor de estilo para simular cómo combinarían con la ropa existente. Las prendas hipotéticas no pasan al placard real hasta confirmación explícita de compra/adquisición.

Esta es una **integración propuesta**, no una funcionalidad implementada ni probada en cuentas reales. El repositorio de Outfit es público; el acceso al Artifact publicado depende de su configuración y no se da por verificado.

### 3. English Journey — profesor de inglés

Un Artifact explica gramática, vocabulario y habilidades de examen. Un recolector programado monitorea guías, libros de dominio público y materiales cuya licencia permita reutilizarlos. El Dot selecciona novedades y propone ejemplos; el tutor genera **ejercicios originales** a partir de material revisado.

1. Preferir API, RSS y descargas masivas autorizadas. Scraping solo donde lo permitan las condiciones; respetar robots, límites y no eludir accesos.
2. La futura versión registrará URL, título, edición, autor, licencia, jurisdicción, fecha, evidencia de derechos y hash.
3. Disponibilidad pública no equivale a dominio público. Bloquear derechos desconocidos; verificar jurisdicción y edición. Traducciones, notas y audios pueden tener derechos diferentes. Respetar atribución y demás condiciones.
4. No copiar preguntas de exámenes comerciales, claves ni manuales protegidos. Enlazar material oficial y crear ejercicios nuevos de las habilidades generales evaluadas, sin reconstruir preguntas protegidas. No se distribuye material real de exámenes.
5. Revisión humana de derechos, procedencia y calidad del inglés antes de publicar. La aprobación no es garantía jurídica.

**Ejemplo original:** “I was about to leave when the phone rang.” El tutor explica *be about to + verbo*, pide una nueva oración y ofrece retroalimentación. No es una pregunta de un examen real. El ejemplo incluido tiene una URL ficticia.

Fuentes potenciales para evaluar: [derechos de Project Gutenberg](https://www.gutenberg.org/help/copyright.html), [política de automatización](https://www.gutenberg.org/policy/robot_access.html) (utilizar vías o mirrors autorizados, no rastrear el sitio destinado a personas) y [herramientas de dominio público de Creative Commons](https://creativecommons.org/public-domain/). Verificar cada obra y jurisdicción. No importamos estos conjuntos de datos al repositorio.

El recolector programado y el adaptador productivo siguen propuestos; un Artifact diagnóstico de inglés se probó en vivo vía Sheets. Ver [arquitectura en español](docs/ARCHITECTURE.md) e [instrucciones propuestas para agentes](examples/prompts.md).

### 4. Potencial: consultas en lenguaje natural sobre una plataforma de ventas sin documentación

Una empresa tiene una plataforma propia de ventas, cuya interfaz y modelo de datos están poco documentados. Con autorización del propietario y un entorno de pruebas de solo lectura, el Dot investiga el comportamiento observable, entrevistas, exportaciones y metadatos permitidos; propone un diccionario de datos y mapeos verificables. Esto es descubrimiento o ingeniería inversa **autorizada**, no búsqueda de vulnerabilidades, elusión de controles, extracción de secretos ni acceso a sistemas de terceros.

El Bridge versiona contratos, evidencia, relaciones, pruebas y cambios del esquema. Un Artifact ofrece una interfaz de lenguaje natural: convierte una pregunta verbosa a una consulta parametrizada, explica supuestos y devuelve una propuesta de solo lectura. Ejemplo sobre **tablas y columnas ficticias**:

> “Mostrame cuánto vendió cada sucursal el mes pasado, sin contar devoluciones, y ordenalo de mayor a menor.”

```sql
SELECT branch_id, SUM(net_amount) AS net_sales
FROM sales_demo
WHERE sold_at >= :start_date AND sold_at < :end_date
  AND is_return = FALSE
GROUP BY branch_id
ORDER BY net_sales DESC
LIMIT 100;
```

La consulta es ilustrativa, no un esquema descubierto. Debe validarse contra la semántica de devoluciones, fechas, moneda y permisos reales; si falta un dato, pedir aclaración, no inventarlo. Un backend confiable aplica una lista permitida de tablas/columnas, parámetros, límites, timeout, identidad de solo lectura y validación de AST; el SQL libre generado por el modelo **no se ejecuta directamente**. No se accede a datos personales ni transaccionales reales durante la demo.

**Por qué la combinación:** con un Artifact aislado se puede traducir texto a SQL, pero no aparece automáticamente un contrato actualizado y verificado; con un Dot aislado se puede descubrir el esquema, pero falta una interfaz estable, gobernada y reutilizable por usuarios. El Bridge permite conservar la investigación y reutilizarla sin redescubrir la plataforma en cada consulta. Un único plan puede bastar si la documentación es estable o el proveedor ya ofrece ambas capacidades. Sin autorización o acceso legítimo a fuentes de metadatos, este caso no es viable. Es un ejemplo potencial, no una función implementada.

## Cuándo conviene — y cuándo no

| Situación | Elección razonable |
|---|---|
| Datos que cambian con frecuencia, fuentes heterogéneas, excepciones, varias aplicaciones que reutilizan evidencia | Bridge + agente + consumidor, con actualización incremental y revisión |
| Tarea puntual, resumen de un PDF, pregunta sencilla o búsqueda ocasional | Solo chat/Dot/Artifact; un Bridge agrega fricción |
| Una fuente estable con API documentada y transformación predecible | Script/API + aplicación; no hace falta un agente |
| Tutorial o herramienta con contenido estático | Solo Artifact o aplicación convencional |
| Muy bajo volumen y API económica, o un único proveedor ya cubre el flujo | Un plan o API directa puede costar menos |
| Servicio crítico, alta concurrencia, tiempo real estricto o un SLA contractual | Backend y APIs autorizadas con infraestructura y controles; no depender de cuotas personales |
| Datos sensibles, permisos no verificables o transferencia prohibida | No integrar hasta resolver gobernanza; considerar procesamiento local |
| Fuentes no autorizadas, sin evidencia verificable, o alta incertidumbre legal | No automatizar publicación; revisión especializada o descartar |
| No se puede mantener un contrato de datos, revisión o autenticación | Simplificar. Dos modelos conectados no solucionan la gobernanza |

**Criterio:** si compartir y actualizar datos entre dominios cuesta más que resolverlos aisladamente, no usar esta arquitectura. Los USD 40 son una referencia de suscripciones personales, antes de infraestructura/impuestos/API y revisión; no garantizan herramientas ni volumen. Medir costo por resultado aprobado, latencia, calidad, mantenimiento y cobertura.

## Inicio rápido

Python 3.12+, sin API keys de IA. Cloná el repositorio y ejecutá:

```bash
python -m venv .venv
source .venv/bin/activate
# PowerShell: .venv\Scripts\Activate.ps1
pip install -e '.[test]'
make demo
```

`make demo` ejecuta un ejemplo aislado con base temporal (o `python examples/run_local_demo.py`). Para iniciar REST y MCP: `make serve` o `python -m uvicorn dot_artifact_bridge.service:app --host 127.0.0.1 --port 8000`. Para pruebas: `make test` o `python -m pytest`. Docker: `docker build -t dot-artifact-bridge .` y `docker run --rm -p 127.0.0.1:8000:8000 dot-artifact-bridge`.

REST y Swagger: http://127.0.0.1:8000/docs · MCP: http://127.0.0.1:8000/mcp · salud: http://127.0.0.1:8000/health

**Solo localhost:** sin autenticación ni roles aplicados por el servidor. No exponer por túneles ni internet, ni cargar datos privados. SQLite: `bridge-v03.sqlite3` o `BRIDGE_V03_DB`. La distribución v0.4 conserva el contrato y rutas v3.

### Ejemplo ejecutable

```bash
curl -s -X POST http://127.0.0.1:8000/v3/candidates \
  -H 'Content-Type: application/json' -d @examples/english-phrasal-pack.json
curl -s 'http://127.0.0.1:8000/v3/published?project=english-journey'
# Copiar id de la respuesta de envío:
ID=YOUR_RECORD_ID
curl -s -X POST "http://127.0.0.1:8000/v3/review/$ID?approved=true"
curl -s "http://127.0.0.1:8000/v3/published/$ID"
```

Con base nueva la lista publicada empieza vacía. Duplicados exactos idempotentes. MCP Inspector o cliente Python oficial permiten probar el servicio local. El revisor local es simulado en el ejemplo; no es autorización productiva.

| REST | Función |
|---|---|
| POST /v3/candidates | Enviar candidato |
| POST /v3/candidates/batch | Lote atómico de 1–100 |
| GET /v3/pending?project=... | Pendientes |
| POST /v3/review/{id}?approved=true | Aprobar/rechazar |
| GET /v3/published?project=... | Registros aprobados después del cursor |
| GET /v3/published/{id} | Registro aprobado completo |

| MCP | Rol previsto (no aplicado por el demo) |
|---|---|
| propose | Curador envía candidato y recibe ID |
| published_metadata | Consumidor accede a metadatos aprobados (hasta 20) |

## Pruebas y medición reproducibles

`make test` ejecuta validación, deduplicación, atomicidad, exclusión de pendientes y conexión REST/MCP por loopback. [Benchmark histórico v0.2](CHANGELOG.md): 20 registros sintéticos, 8.000 caracteres por evidencia; JSON compacto de 5.059 bytes frente a 165.731 bytes (96,95% menos bytes serializados). No son tokens, dinero ni latencia. No se atribuye esa medición a v0.4.

## Prerrequisitos para producción (integración sintética privada probada)

1. Dot: usuario mayor de edad, cuenta Plus y región elegible; abrir [Dots](https://chatgpt.com/dots) en espacio personal. Si no aparece creación, no comprar otro plan sin confirmar elegibilidad.
2. Bridge: desplegar **una versión autenticada y autorizada**, no este demo local; URL HTTPS, OAuth/identidades de alcance mínimo, aislamiento por proyecto, base durable, revisión, logs y pruebas de seguridad. No hay endpoint remoto desplegado en este repositorio.
3. Extremo Dot: comprobar conector permitido. El túnel privado ya fue probado con propuesta real del Dot y lectura de publicación aprobada. Usar solo el piloto sintético acotado hasta implementar aislamiento productivo. Alternativa probada: conector de Drive/Sheets; ninguno de los pilotos demuestra ejecución desatendida.
4. Extremo Artifact: en una copia editable, añadir conector remoto compatible (Claude Pro admite conectores en Artifacts), autorizar lectura de aprobados y feedback acotado pendiente; el runtime privado ya fue probado según el reporte. No esperar ejecución en segundo plano.
5. Ensayo: Dot produce candidato sintético; Bridge registra pendiente; Artifact no lo muestra; revisor independiente aprueba; Artifact refresca y muestra mismo ID; comprobar reintento, retiro, y separación entre proyectos. Solo después activar una tarea recurrente y medir costo.

Para un Artifact compartido, cada visitante normalmente autoriza sus propias conexiones; no publicar tokens ni depender del acceso del propietario. Las pruebas Python ejercitan el contrato; el piloto real de Sheets y el piloto privado de MCP directo aportan evidencias complementarias.

## Hoja de ruta

- [x] REST y MCP locales, revisión y pruebas.
- [x] Respuestas acotadas y benchmark sintético.
- [x] Dot real: lectura de README + fixture público, verificada contra el JSON original (sin escritura ni tareas programadas).
- [x] Piloto real: Dot escribe en Drive y Artifact de diagnóstico lee el valor nuevo al refrescar ([evidencia](docs/EVIDENCE.md)).
- [x] English Journey en vivo: pack aprobado importado por Claude Artifact, recibo devuelto al Dot y verificado de forma independiente ([QA](docs/EVIDENCE.md)).
- [ ] HTTPS autenticado, OAuth, roles, auditoría, límites, pruebas de seguridad y hosting durable.
- [ ] Política de derechos, recolector, versionado y procesamiento.
- [x] Dot y MCP privado: propuesta y lectura; Claude conector y runtime real del Artifact: importación y escritura (reporte con controles del servidor). Depende de cuenta y espacio.
- [x] Mismo ID sintético aprobado leído en ambos clientes; feedback del Artifact enviado como pendiente.
- [x] Aprobación humana del feedback y lectura de publicación 2 por Dot; ChatGPT confirmó el registro mediante MCP list/get independiente. Medir calidad y costos por separado.
- [x] Prototipo sintético MCP Events aislado: suscripción, outbox, entrega firmada y reintentos; seis pruebas offline.
- [x] Verificar suscripción y notificación autónoma reales del Dot (un evento sintético privado).
- [ ] Validar en vivo la integración local v0.7 y la renovación y cancelación reales.
- [ ] Adaptador de RAG/actualización del Artifact; índice incremental y recuperación del último estado válido.

Documentación oficial: [Dots](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot), [OpenAI MCP](https://developers.openai.com/api/docs/guides/custom-mcp-server), [MCP Events](https://developers.openai.com/plugins/build/mcp-events), [Claude Artifacts](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them), [conectores Claude](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp). Confirmar disponibilidad vigente antes de desplegar.

[Informe de pruebas v0.2.1](CHANGELOG.md)

## Comunidad

[Abrir issue](https://github.com/cesarriat/dot-artifact-bridge/issues/new/choose) · [Proponer cambios](https://github.com/cesarriat/dot-artifact-bridge/pulls) · [Guía de contribución](CONTRIBUTING.md) · [Seguridad](SECURITY.md)

Bienvenidas críticas técnicas, arquitecturas alternativas, experimentos reproducibles y traducciones. No adjuntar material protegido de libros/exámenes ni secretos.

**Autor y contacto:** [César Riat — cesarriat.com](https://cesarriat.com). MIT cubre el código y documentación originales, no fuentes de terceros ni marcas.
