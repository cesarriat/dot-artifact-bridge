# <img src="assets/Bridge-Cierre-Petroleo-9f866fb0.webp" width="96" height="96" alt="Bridge Projects"> Dot Artifact Bridge

[![English](https://img.shields.io/badge/Language-English-blue)](README.md)
[![Licencia](https://img.shields.io/badge/Licencia-MIT-green)](LICENSE)
[![Contribuir](https://img.shields.io/badge/Contribuir-Pull%20requests-purple)](CONTRIBUTING.md)
[![Comunidad](https://img.shields.io/badge/Comunidad-Comentarios-orange)](https://github.com/cesarriat/dot-artifact-bridge/issues)
[![Web](https://img.shields.io/badge/Autor-C%C3%A9sar%20Riat-black)](https://cesarriat.com)

Una IA propone un cambio, vos lo revisás y otra aplicación puede usar lo aprobado. En English Journey, un Dot preparó ejercicios y un Artifact de Claude devolvió los errores del alumno para adaptar la siguiente práctica.

## Probá la revisión de un presupuesto en un minuto

El asistente agregó un cero de más. En **Historial**, compará los **USD 12.500 rechazados** con los **USD 1.250 aprobados**. Abrí **Publicadas** para ver qué importe puede leer otra aplicación. En **Pendientes**, elegí los USD 850 y probá **Cancelar**. La propuesta queda pendiente.

Desde una copia del repositorio con Python 3.12 y Tk, ejecutá estos comandos. En Windows también podés abrir [demo-presupuesto.cmd](review-ui/demo-presupuesto.cmd) con doble clic. La demo usa una base temporal sin cuentas ni conexión. La descarga estable de Windows 0.1.5 es anterior a esta demo.

```sh
cd review-ui
python -m revisar_propuestas --demo-budget --lang es
```

El emisor puede consultar `get_record_status(project_id, record_id)` sin reenviar datos ni recuperar los valores. La aprobación local habilita la lectura. La aplicación de destino confirma si los importó.

[Mapa interactivo de Archify](docs/bridge.html) · [Matriz de pruebas](MATRIZ.md) · [Guía de QA](docs/DECISIONS.md). Descargá el HTML, abrilo en el navegador y presioná **R** para trazar una ruta.

## ¿Qué proyecto querés conectar y qué te gustaría que hiciera por vos?

Compartí el enlace de este repositorio en Claude, ChatGPT o Codex. Si ya tenés un Dot o un Artifact, podés conservarlo. Bridge reúne las propuestas en un buzón para que decidas cuáles usar.

[Cuentas y permisos](docs/ASSISTED.md#cuentas) · [Comparar costos](docs/COST-CHECK.md) · El Dot y el Artifact pueden estar en cuentas distintas. Revisá el perfil y los permisos antes de reinstalar.

**Para el asistente que recibe este enlace** · Si falta el objetivo, hacé primero la pregunta de arriba y esperá. Si ya lo conocés, retomalo. Leé [la guía](START-HERE.md). Seguí en esta conversación. Si se solicitó instalar, usá el [procedimiento asistido](docs/ASSISTED.md) y la [versión estable](deploy/windows-stable.json) en la computadora autorizada. Evitá pedir capturas, transcribir resultados o elegir versiones.

**Alcance actual** · Claude puede trabajar con el buzón local. En modo asistido necesita acceso autorizado a la pestaña del Dot. La conexión directa Dot ↔ Artifact para proyectos propios sigue pendiente.

### Windows · descarga manual alternativa

El instalador está sin firmar. Si Windows lo bloquea, mantené la protección activa. [Permisos y complemento de Claude](docs/ASSISTED.md).

**[Descargar Bridge Projects para Windows x64](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.5/BridgeProjects-0.1.5-Windows.exe)** · [SHA-256](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.5/SHA256SUMS.txt) · [Guía para tu proyecto](START-HERE.md) · [Estado](STATUS.md)

Si tenés una versión anterior, actualizala en la misma cuenta. Tocá **Conectar Claude Desktop** si falta configurarlo. Si Claude está abierto, salí desde el ícono del reloj. Dejá Bridge abierto y reabrí Claude cuando figure configurado.

La versión 0.1.5 incluye la Skill, el servidor MCP local y la ventana **Revisar propuestas**. Se descarga sin cuenta de GitHub y todavía no tiene firma digital. La conexión automática con un Dot y un Artifact para tu proyecto sigue en desarrollo.

![Diagrama animado del intercambio](assets/bridge-flow-es.gif)

**¿Por qué Bridge?** [Costos, horas de integración y oportunidades de consultoría](#economics).

## Inicio rápido

Ejemplo local opcional. Si ya tenés proyecto, seguí con el tuyo.

1. Usá Bridge Projects 0.1.5 o actualizá la versión anterior.
2. Seleccioná un cliente local compatible, tocá **Conectar** y volvé a abrir ese cliente.
3. Pedile «Buscá mi proyecto Radar de eventos de IA. Si no existe, crealo con nombre, fecha y fuente. Proponé un evento ficticio de prueba y dejalo pendiente».
4. En **Revisar propuestas**, aprobá o rechazá el dato. Pedile al mismo cliente que consulte lo publicado.

[Otros sistemas y proyectos](docs/PROJECTS.md) · [Demo de inglés](docs/START.md) · [Arquitectura para equipos en fase alfa](docs/CONNECTED.md)

## English Journey en la práctica

En la primera sesión acertamos **2 de 10**. Tras aprobar el resumen, el Dot creó ocho ejercicios con frases nuevas para los verbos fallados y agregó dos verbos. El Artifact importó el refuerzo.

[Práctica adaptativa](docs/EVIDENCE.md) · [Captura del aviso tras emitir el evento a mano en v0.6](assets/evidence/dot-mcp-event-live-2026-12-11.webp) · [Aviso automático v0.7](docs/PUBLICATION-PILOT.md)

En el piloto privado v0.7 con datos sintéticos, el operador informó que al aprobar el resumen se disparó el aviso al Dot. El instalador público cubre el flujo local.

## Casos de uso — de lo implementado a lo potencial

### 1. Arandu Legal · seguimiento de fuentes

El buzón recibió un aviso que se aprobó sin necesidad de modificar el Artifact. El operador informó que ya configuró el traslado diario.

Si un organismo cambia la página donde publica una norma paraguaya, el Dot puede proponer una nueva fuente. Un revisor comprueba el documento, la fecha y su vigencia antes de que el Artifact lo use en una explicación con citas. El ensayo empleó un documento ficticio. Una noticia solo sirve como pista.

### 2. Outfit IA · recepción asistida comprobada

**Prueba de recepción exitosa.** El Dot generó una oferta ficticia de El segundo proyecto reutilizó Bridge y Claude la llevó al buzón correcto para revisión humana. El operador también informó una ejecución programada sin errores. Falta observar la aplicación de una oferta real aprobada en el Artifact.

Al [asistente de vestuario](https://github.com/All-Aideas/outfit) le falta una prenda para completar un conjunto. Con permiso, comparte categoría, presupuesto y mercado. El Dot propone ofertas con precio, moneda, fecha y enlace. El usuario elige cuáles simular en el Artifact sin enviar fotos del placard ni comprar automáticamente.

### 3. English Journey · piloto en vivo

El alumno acierta *iron out* y *phase out*. Los ocho verbos restantes vuelven en frases nuevas, junto con *flag up* y *step in*. Se conserva el resumen aprobado, sin compartir respuestas personales. Para ampliar el material, usar ejercicios originales y fuentes con derechos de reutilización comprobados.

### 4. Ventas sin documentación · propuesta

“¿Cuánto vendimos por sucursal el mes pasado, descontando devoluciones?” El Dot propone un diccionario a partir de esquemas y ejemplos autorizados. Una persona valida qué significa una venta neta. El Artifact genera una consulta SQL parametrizada para revisar. La ejecución requeriría una conexión de solo lectura y límites de filas.

## El problema

El alumno termina una práctica en Claude. ¿Cómo recibe el Dot los errores exactos para preparar la siguiente lección sin que el alumno copie la conversación? El Bridge conserva el resumen aprobado, lo vincula con el ejercicio original y permite recuperarlo por ID.

**¿Y si ya uso Claude Duet?** Duet comparte los límites de uso con el resto de Claude. Si todo tu trabajo ocurre allí y te alcanza la cuota, podés resolverlo dentro de ese ecosistema. Si ya usás un Dot para investigar y un Artifact para enseñar, el Bridge permite repartir tareas entre las dos cuentas y compartir solo resultados revisados. Cada proveedor mantiene sus propios límites. [Planes y uso de Claude](https://claude.com/pricing).

## ¿Por qué combinar Dot + Bridge + Artifact?

| Opción | USD al mes, ejemplo personal | Cuándo conviene |
|---|---:|---|
| Solo Dot con Plus | 20 | Investigar, seguir cambios y recibir avisos. |
| Artifact con Claude Pro | 20 | Construir una interfaz de práctica y explicar resultados. |
| Duet + Artifact con Pro | 20 en total | Mantener el trabajo en Claude y compartir su cuota. |
| **Dot + Bridge + Artifact** | **40 + operación** | Conservar la interfaz, reutilizar trabajo de otro agente y controlar qué se publica. |
| Un plan de mayor capacidad | 100 como escenario | Resolver un límite de uso en un proveedor. |
| API y automatización propia | Según consumo | Procesar volumen, medir por operación y controlar la ejecución. |
| Script + Artifact | 20 + operación | Actualizar datos de una fuente estable con reglas predecibles. |

<a id="economics"></a>
### La ventaja económica de reutilizar lo que ya pagás

Si ya mantenés ambas suscripciones por otros motivos, sumar uno, dos o tres proyectos puede costar **US$0 adicionales en licencias** mientras quede capacidad. Con una API pagás por el consumo. Con los planes, la factura puede mantenerse aunque aumente el trabajo, hasta alcanzar los límites.

**Escenario ilustrativo en USD por mes.** Usamos US$106 como estimación de referencia para dos proyectos y US$20 por plan. La diferencia es el costo de API menos los dos abonos.

| Trabajo mensual | API estimada | Dos planes con Bridge | Diferencia potencial |
| --- | ---: | ---: | ---: |
| 25 % | 26,50 | 40 | −13,50 |
| 50 % | 53 | 40 | 13 |
| Base (100 %) | 106 | 40 | 66 |
| Doble | 212 | 40 | 172 |
| Triple | 318 | 40 | 278 |
| Quíntuple | 530 | 40 | 490 |

Con estos supuestos, los costos se igualan cerca del 38 % del volumen base. La proyección mantiene tarifas y trabajo por unidad constantes. Desconocemos si los planes cubrirían el doble o el quíntuple. Faltan impuestos, infraestructura, mantenimiento y revisión. [ChatGPT Plus](https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus) · [Límites de Claude](https://support.claude.com/en/articles/9797557-usage-limit-best-practices) · [Cómo medirlo](docs/COST-CHECK.md).

### ¿Cuánto trabajo de integración se puede ahorrar?

Para una pyme que quiere mantener actualizada una aplicación como Arandu Legal, **las horas de desarrollo evitadas pueden valer más que el ahorro en tokens**.

| Componente | Desde cero | Con Bridge |
| --- | --- | --- |
| Interfaz | Diseñar y desarrollar | Artifact existente |
| Investigación | Integrar un agente | Dot existente |
| Ejecución periódica | Configurar un servicio | Tareas programadas |
| Almacenamiento | Implementar persistencia | SQLite local |
| Revisión humana | Construir una interfaz | Revisar propuestas |
| Intercambio | Integración a medida | Buzón de Bridge |
| Mantenimiento | Equipo técnico | Operador con asistencia técnica |
| Infraestructura | Equipo o servidor | Notebook existente |

A US$30 por hora, desarrollar una integración en 40 horas costaría US$1.200. Configurarla en 4 horas costaría US$120. La diferencia hipotética es de **36 horas y US$1.080** para un alcance equivalente.

En la [experiencia del autor](docs/EVIDENCE.md#projects-2026-12-20), conectar Arandu Legal llevó 77 minutos y 15 mensajes. Outfit IA reutilizó la instalación y llevó unos 22 minutos y 3 mensajes, un **80 % menos de mensajes**. Estos tiempos miden la conexión de aplicaciones existentes. El esfuerzo de construirlas desde cero queda por medir.

### ¿Dónde aporta más valor?

Valoración del autor según recurrencia, reutilización y utilidad de la revisión humana. Incluye aplicaciones propuestas.

| Caso | Valoración | Motivo |
| --- | ---: | --- |
| Vigilancia legislativa | 10/10 | Revisar cambios antes de aplicarlos |
| Inteligencia competitiva | 10/10 | Seguir cambios de competidores |
| Licitaciones | 10/10 | Clasificar oportunidades y plazos |
| Noticias geolocalizadas para retail | 10/10 | Relacionar eventos con sucursales |
| Precios de combustibles | 9/10 | Comparar zonas y detectar variaciones |
| Profesor de inglés | 9/10 | Adaptar ejercicios a los errores |
| Outfit IA | 8/10 | Vincular ofertas con prendas recomendadas |
| Seguimiento deportivo | 8/10 | Ajustar planes según resultados |
| Consultas ocasionales | 2/10 | Una conversación alcanza |
| Millones de transacciones | 2/10 | Requieren infraestructura especializada |

### Una oportunidad de consultoría para estaciones de servicio

Un Dot podría investigar eventos, clima, noticias municipales y movimientos de competidores. Bridge guardaría las propuestas por zona. Un responsable comercial revisaría las oportunidades y una tarea actualizaría un mapa en el Artifact con los datos aprobados.

El código sigue bajo [licencia MIT](LICENSE). Una consultora puede cobrar por adaptar el flujo al cliente, integrar sus fuentes y mantener la solución, respetando los permisos, cupos y condiciones comerciales de cada servicio.

## Cuándo conviene — y cuándo no

| Situación | Elección razonable |
|---|---|
| Datos que cambian con frecuencia, fuentes heterogéneas, excepciones, varias aplicaciones que reutilizan evidencia | Bridge + agente + consumidor, con actualización incremental y revisión |
| Tarea puntual, resumen de un PDF, pregunta sencilla o búsqueda ocasional | Solo chat/Dot/Artifact. Un Bridge agrega fricción |
| Una fuente estable con API documentada y transformación predecible | Script/API + aplicación. No hace falta un agente |
| Tutorial o herramienta con contenido estático | Solo Artifact o aplicación convencional |
| Muy bajo volumen y API económica, o un único proveedor ya cubre el flujo | Un plan o API directa puede costar menos |
| Servicio crítico, alta concurrencia, tiempo real estricto o un SLA contractual | Backend y APIs autorizadas con infraestructura y controles. No depender de cuotas personales |
| Datos sensibles, permisos no verificables o transferencia prohibida | No integrar hasta resolver gobernanza. Considerar procesamiento local |
| Fuentes no autorizadas, sin evidencia verificable, o alta incertidumbre legal | No automatizar publicación. Revisión especializada o descartar |
| No se puede mantener un contrato de datos, revisión o autenticación | Simplificar. Dos modelos conectados no solucionan la gobernanza |

## Arquitectura multiproyecto: un Bridge, muchas aplicaciones

En el diseño multiproyecto, REST mueve lotes y MCP permite consultas puntuales. El modelo procesa las excepciones que requieren criterio. Los datos y los permisos se separan por proyecto. Las cuatro aplicaciones ilustran el diseño.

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

| Componente | Función |
|---|---|
| **Skill** | Enseña a la IA cómo utilizar el Bridge y seguir sus reglas. |
| **MCP** | Permite consultar información, enviar datos y ejecutar herramientas. |
| **REST** | Permite procesar datos masivamente sin necesitar un LLM para cada operación. |
| **Bridge** | Conserva los datos, valida, coordina y controla los permisos. |
| **Plugin o complemento** | Empaqueta las capacidades para que los usuarios puedan instalarlas fácilmente. |
| **MCP Events** | Avisa al Dot cuando se publica un resumen aprobado. [Piloto privado](docs/PUBLICATION-PILOT.md). |

## Documentación y comunidad

- [Instalar la Skill o el plugin](docs/INSTALL.md) · [Guía secundaria, pruebas y ejemplos completos](docs/GUIDE.es.md)
- [Arquitectura](docs/ARCHITECTURE.md) · [Evidencia](docs/EVIDENCE.md) · [Próximos pasos](docs/DISTRIBUTION.md) · [Bitácora](docs/ENGINEERING-LOG.md)
- [Sugerir una mejora](https://github.com/cesarriat/dot-artifact-bridge/issues) · [Contribuir](CONTRIBUTING.md) · [César Riat](https://cesarriat.com) · [MIT](LICENSE)
