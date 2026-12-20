# <img src="assets/Bridge-Cierre-Petroleo-9f866fb0.webp" width="96" height="96" alt="Bridge Projects"> Dot Artifact Bridge

[![English](https://img.shields.io/badge/Language-English-blue)](README.md)
[![Licencia](https://img.shields.io/badge/Licencia-MIT-green)](LICENSE)
[![Contribuir](https://img.shields.io/badge/Contribuir-Pull%20requests-purple)](CONTRIBUTING.md)
[![Comunidad](https://img.shields.io/badge/Comunidad-Comentarios-orange)](https://github.com/cesarriat/dot-artifact-bridge/issues)
[![Web](https://img.shields.io/badge/Autor-C%C3%A9sar%20Riat-black)](https://cesarriat.com)

Una IA propone un cambio, vos lo revisás y otra aplicación puede usar lo aprobado. En English Journey, un Dot preparó ejercicios y un Artifact de Claude devolvió los errores del alumno para adaptar la siguiente práctica.

## Paso 1 · Copiá este mensaje en un chat nuevo de Claude

Podés empezar sin instalar nada. Usá el botón de copiar del bloque y pegalo en Claude. También funciona como guía si empezás en ChatGPT.

```text
Quiero conectar un Dot de ChatGPT con un Artifact de Claude.
Repo del proyecto: https://github.com/cesarriat/dot-artifact-bridge
Leé https://raw.githubusercontent.com/cesarriat/dot-artifact-bridge/main/START-HERE.md y consultá STATUS.md en el repo. Si no podés abrirlos, avisame.

Explicame con un ejemplo qué podrían hacer juntos. Preguntame qué quiero lograr y qué tengo armado. Aceptá una respuesta en mis palabras, incluso “todavía nada”. Si podés ver mis Artifacts, ayudame a elegir el que sirve. Si no, pedime solo su nombre o una descripción. No inventes accesos.

Guiame de a un paso. Reutilizá lo existente. Antes de instalar, revisá en modo lectura qué está disponible. Si algo falla, identificá la causa, corregí lo que esté autorizado y probá solo ese paso. No dupliques datos ni repitas pilotos. Si tengo que cambiar de app, decime dónde ir y dejame el mensaje listo para pegar. No pidas claves ni apruebes por mí.
```

**Paso 2 · Contestá como te salga.** Por ejemplo, «Ya tengo un Artifact de presupuestos. Quiero que un Dot busque precios y que yo decida cuáles incorporar». El asistente te guiará según tu caso.

### Descarga local si la necesitás

**[Descargar Bridge Projects para Windows x64](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.0/BridgeProjects-0.1.0-Windows.exe)** · [SHA-256](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.0/SHA256SUMS.txt) · [Guía para tu proyecto](START-HERE.md) · [Estado](STATUS.md)

El instalador público 0.1.0 todavía muestra el ícono violeta anterior. Si ya tenés Bridge Projects, abrilo y conectá solo la app que querés sumar.

La versión 0.1.0 incluye la Skill, el servidor MCP local y la ventana **Revisar propuestas**. Se descarga sin cuenta de GitHub y todavía no tiene firma digital. La conexión automática con un Dot y un Artifact para tu proyecto sigue en desarrollo.

![Diagrama animado del intercambio](assets/bridge-flow-es.gif)

## Inicio rápido

Ejemplo local opcional. Si ya tenés proyecto, seguí con el tuyo.

1. Instalá Bridge Projects. Si ya está instalado, abrilo y reutilizá tu conexión.
2. Seleccioná un cliente local compatible, tocá **Conectar** y volvé a abrir ese cliente.
3. Pedile «Buscá mi proyecto Radar de eventos de IA. Si no existe, crealo con nombre, fecha y fuente. Proponé un evento ficticio de prueba y dejalo pendiente».
4. En **Revisar propuestas**, aprobá o rechazá el dato. Pedile al mismo cliente que consulte lo publicado.

[Otros sistemas y proyectos](docs/PROJECTS.md) · [Demo de inglés](docs/START.md) · [Arquitectura para equipos en fase alfa](docs/CONNECTED.md)

## English Journey en la práctica

En la primera sesión acertamos **2 de 10**. Tras aprobar el resumen, el Dot creó ocho ejercicios con frases nuevas para los verbos fallados y agregó dos verbos. El Artifact importó el refuerzo.

[Práctica adaptativa](docs/EVIDENCE.md) · [Captura del aviso tras emitir el evento a mano en v0.6](assets/evidence/dot-mcp-event-live-2026-12-11.webp) · [Aviso automático v0.7](docs/PUBLICATION-PILOT.md)

En el piloto privado v0.7 con datos sintéticos, el operador informó que al aprobar el resumen se disparó el aviso al Dot. El instalador público cubre el flujo local.

## Casos de uso — de lo implementado a lo potencial

### 1. Arandu Legal · piloto sintético

Si un organismo cambia la página donde publica una norma paraguaya, el Dot puede proponer una nueva fuente. Un revisor comprueba el documento, la fecha y su vigencia antes de que el Artifact lo use en una explicación con citas. El ensayo empleó un documento ficticio. Una noticia solo sirve como pista.

### 2. Outfit IA · integración propuesta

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

Si ya pagás ambos planes, el costo adicional de suscripción puede ser cero. Si solo tenés Claude Pro, sumar Plus agrega USD 20 al mes en este ejemplo. Frente a USD 100, la diferencia nominal es USD 60 antes de impuestos, infraestructura, mantenimiento y revisión. Las opciones ofrecen capacidades distintas.

**USD 20 es el precio del abono.** No representa un saldo de API ni revela el costo interno por token. Sin datos de costos del proveedor no podemos afirmar que el plan esté subsidiado. Compará costo por tarea aprobada y porcentaje de tareas completadas dentro de cuota. [Plus](https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus) · [Pro y Duet](https://claude.com/pricing) · [Modelo económico](docs/ARCHITECTURE.md#economic-rationale).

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
