# Guía técnica y antecedentes

[Inicio](../README.es.md) · [Instalar Bridge Onboarding](INSTALL.md) · [Plan actual](DISTRIBUTION.md)

## Google Sheets como alternativa opcional

El piloto adaptativo de English Journey usó el [kit de Sheets](../kit/README.md). Esta sección aplica solo a ese recorrido. Podés usar el plugin de orientación y tu propio MCP sin conectar Google.

### Requisitos para Google Sheets (antes del bootstrap)

1. En ChatGPT, abrí **Plugins / Apps → Google Drive → Conectar**; iniciá sesión con la cuenta de Google propietaria o editora de la hoja de prueba. [Guía oficial](https://help.openai.com/es-419/articles/10929079-google-drive-app-and-setup-in-chatgpt).
2. En Claude, habilitá **+ → Connectors → Google Sheets** y autorizá la cuenta que accede al mismo archivo. [Guía oficial](https://support.claude.com/en/articles/10166901-use-google-workspace-connectors). Permití el conector en el Artifact cuando lo solicite.
3. Usá una hoja de prueba **restringida** y verificá que cada entorno pueda leer el desafío y agregar filas a su pestaña de entrada. Conectar el chat no demuestra que el Dot o el Artifact tengan las mismas herramientas. Si falla la escritura, revisá la cuenta, los permisos y la disponibilidad del entorno; informá el error. No hagas pública la hoja para sortear controles.

Este transporte personal no requiere un MCP propio ni una API key de inferencia.

## Evidencia histórica de los pilotos

**Kit v0.4 · protocolo v0.3 · REST-first, conectores como primer canal personal.** Proyecto independiente de César Riat, sin afiliación con OpenAI ni Anthropic. [Contrato](SPEC.md#español) · [QA y evidencia en vivo](EVIDENCE.md).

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

No se usaron API keys de inferencia en los pilotos; cuotas de suscripción e infraestructura siguen aplicando. No hay endpoint productivo público. Los dos pilotos originales terminaron con edición por enlace, solo con datos de prueba no sensibles. El piloto de inglés funcionó tras habilitar edición por enlace; no es un canal productivo seguro. [Piloto original](EVIDENCE.md). [Prueba local](#inicio-rápido).


[Arquitectura y economía](../README.es.md#arquitectura-multiproyecto-un-bridge-muchas-aplicaciones) · [Configurar primer Dot](../kit/README.md) · [Comparación de costos](ARCHITECTURE.md#economic-rationale)

## Casos de uso — de lo implementado a lo potencial

### 1. Arandu Legal — normativa de Paraguay (piloto sintético)

Un monitor de fuentes oficiales detecta novedades o modificaciones. El Dot investiga excepciones, contrasta fuentes y propone candidatos con URL, identificador y fecha. El Bridge conserva versiones, estado de revisión y trazabilidad; el Artifact mantiene su conocimiento jurídico y consulta solo evidencia aprobada. Nunca se confunde una noticia, proyecto de ley o publicación social con una norma vigente. Se requiere validación jurídica humana.

**Ejemplo:** una fuente oficial cambia su estructura; el Dot identifica la página alternativa y propone un candidato, el revisor comprueba la fuente y el Artifact incorpora el cambio aprobado en una actualización posterior. El dato ficticio `DEMO-ARANDU-001` sirve para probar el circuito, no es legislación real. [Guía del piloto](../kit/README.md).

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

El recolector programado y el adaptador productivo siguen propuestos; un Artifact diagnóstico de inglés se probó en vivo vía Sheets. Ver [arquitectura en español](ARCHITECTURE.md) e [instrucciones propuestas para agentes](../examples/prompts.md).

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

`make test` ejecuta validación, deduplicación, atomicidad, exclusión de pendientes y conexión REST/MCP por loopback. [Benchmark histórico v0.2](../CHANGELOG.md): 20 registros sintéticos, 8.000 caracteres por evidencia; JSON compacto de 5.059 bytes frente a 165.731 bytes (96,95% menos bytes serializados). No son tokens, dinero ni latencia. No se atribuye esa medición a v0.4.

## Prerrequisitos para producción (integración sintética privada probada)

1. Dot: usuario mayor de edad, cuenta Plus y región elegible; abrir [Dots](https://chatgpt.com/dots) en espacio personal. Si no aparece creación, no comprar otro plan sin confirmar elegibilidad.
2. Bridge: desplegar **una versión autenticada y autorizada**, no este demo local; URL HTTPS, OAuth/identidades de alcance mínimo, aislamiento por proyecto, base durable, revisión, logs y pruebas de seguridad. No hay endpoint remoto desplegado en este repositorio.
3. Extremo Dot: comprobar conector permitido. El túnel privado ya fue probado con propuesta real del Dot y lectura de publicación aprobada. Usar solo el piloto sintético acotado hasta implementar aislamiento productivo. Alternativa probada: conector de Drive/Sheets; ninguno de los pilotos demuestra ejecución desatendida.
4. Extremo Artifact: en una copia editable, añadir conector remoto compatible (Claude Pro admite conectores en Artifacts), autorizar lectura de aprobados y feedback acotado pendiente; el runtime privado ya fue probado según el reporte. No esperar ejecución en segundo plano.
5. Ensayo: Dot produce candidato sintético; Bridge registra pendiente; Artifact no lo muestra; revisor independiente aprueba; Artifact refresca y muestra mismo ID; comprobar reintento, retiro, y separación entre proyectos. Solo después activar una tarea recurrente y medir costo.

Para un Artifact compartido, cada visitante normalmente autoriza sus propias conexiones; no publicar tokens ni depender del acceso del propietario. Las pruebas Python ejercitan el contrato; el piloto real de Sheets y el piloto privado de MCP directo aportan evidencias complementarias.

## Hoja de ruta de integraciones · historial

El [plan vigente](DISTRIBUTION.md) reemplaza estas prioridades históricas.

- [x] REST y MCP locales, revisión y pruebas.
- [x] Respuestas acotadas y benchmark sintético.
- [x] Dot real: lectura de README + fixture público, verificada contra el JSON original (sin escritura ni tareas programadas).
- [x] Piloto real: Dot escribe en Drive y Artifact de diagnóstico lee el valor nuevo al refrescar ([evidencia](EVIDENCE.md)).
- [x] English Journey en vivo: pack aprobado importado por Claude Artifact, recibo devuelto al Dot y verificado de forma independiente ([QA](EVIDENCE.md)).
- [ ] HTTPS autenticado, OAuth, roles, auditoría, límites, pruebas de seguridad y hosting durable.
- [ ] Política de derechos, recolector, versionado y procesamiento.
- [x] Dot y MCP privado: propuesta y lectura; Claude conector y runtime real del Artifact: importación y escritura (reporte con controles del servidor). Depende de cuenta y espacio.
- [x] Mismo ID sintético aprobado leído en ambos clientes; feedback del Artifact enviado como pendiente.
- [x] Aprobación humana del feedback y lectura de publicación 2 por Dot; ChatGPT confirmó el registro mediante MCP list/get independiente. Medir calidad y costos por separado.
- [x] Prototipo sintético MCP Events aislado: suscripción, outbox, entrega firmada y reintentos; seis pruebas offline.
- [x] Verificar suscripción y notificación autónoma reales del Dot (un evento sintético privado).
- [x] [Piloto v0.7](PUBLICATION-PILOT.md) con aviso automático tras aprobación, según el operador.
- [ ] Verificar cancelación y renovación sostenida.
- [ ] Adaptador de RAG/actualización del Artifact; índice incremental y recuperación del último estado válido.

Documentación oficial: [Dots](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot), [OpenAI MCP](https://developers.openai.com/api/docs/guides/custom-mcp-server), [MCP Events](https://developers.openai.com/plugins/build/mcp-events), [Claude Artifacts](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them), [conectores Claude](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp). Confirmar disponibilidad vigente antes de desplegar.

[Informe de pruebas v0.2.1](../CHANGELOG.md)

