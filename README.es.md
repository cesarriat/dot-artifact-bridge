# Dot Artifact Bridge

[![English](https://img.shields.io/badge/Language-English-blue)](README.md)
[![Licencia](https://img.shields.io/badge/Licencia-MIT-green)](LICENSE)
[![Contribuir](https://img.shields.io/badge/Contribuir-Pull%20requests-purple)](CONTRIBUTING.md)
[![Comunidad](https://img.shields.io/badge/Comunidad-Comentarios-orange)](https://github.com/cesarriat/dot-artifact-bridge/issues)
[![Web](https://img.shields.io/badge/Autor-C%C3%A9sar%20Riat-black)](https://cesarriat.com)

Un Dot prepara ejercicios de inglés. Practicás en un Artifact de Claude y, con tu permiso, el resultado vuelve al Dot para preparar la próxima práctica. El Bridge guarda las propuestas y separa la revisión humana de la publicación.

**[Empezá acá · Elegí tu aplicación](docs/START.md)**

[Claude Desktop · extensión local experimental](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/dot-artifact-bridge.mcpb) · [Claude Code y Codex · plugin + Skill + MCP](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-local.zip)

Los paquetes funcionan con ejemplos locales. Conectar el Dot y el Artifact en la nube requiere autorizaciones independientes.

![Diagrama animado del intercambio](assets/bridge-flow-es.gif)

## English Journey en la práctica

En la primera sesión acertamos **2 de 10**. Tras aprobar el resumen, el Dot creó ocho ejercicios con frases nuevas para los verbos fallados y agregó dos verbos. El Artifact importó el refuerzo.

| Recorrido | Evidencia disponible |
|---|---|
| [Ejercicios adaptativos](docs/EVIDENCE.md) | Piloto personal en vivo. [Cómo se hizo](docs/GUIDE.es.md). |
| [Dot → Bridge → Artifact → Dot](docs/CROSS-VENDOR-PILOT.md) | Intercambio MCP privado con datos sintéticos y dos aprobaciones. |
| [Aviso autónomo del Dot](assets/evidence/dot-mcp-event-live-2026-12-11.webp) | El operador emitió un evento de prueba. El Dot avisó sin sondeo. |
| [Aprobación → evento → Dot](docs/PUBLICATION-PILOT.md) | El operador reportó una prueba privada con datos sintéticos. Al aprobar el resumen, el Bridge emitió un evento y el Dot informó el ID del evento, el registro y la secuencia 2 sin otro pedido. |
| [Edición para equipos](docs/CONNECTED.md) | Alfa con PostgreSQL. Identidad y receptor externos simulados en las pruebas. |

**Qué muestra la captura.** En v0.6 el operador emitió la señal de prueba a mano. En [v0.7](docs/PUBLICATION-PILOT.md), aprobar el resumen disparó el aviso automáticamente. Las dos aprobaciones siguieron en manos del operador.

## Inicio rápido

**Si usás Claude Code o Codex**, [descargá Bridge Local](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-local.zip), extraé el ZIP completo y abrí `setup-windows.cmd` en Windows. Elegí Codex CLI, Claude Code o solo preparar. Requiere Python 3.12+, acceso a paquetes de Python y el cliente elegido. También podés pasarle este pedido a tu asistente local.

> Revisá https://github.com/cesarriat/dot-artifact-bridge y docs/INSTALL.md. Si ya tengo una conexión operativa, conservala. Si necesito una instalación nueva, instalá Bridge Local para este cliente. Verificá el acceso en modo lectura, sin abrir túneles ni aprobar registros.

El instalador prepara una base de prueba, el servidor MCP local y un plugin con la Skill. **Si ya tenés servidor**, podés usar solamente la Skill o el plugin de orientación. [Guía de instalación](docs/INSTALL.md).

**Claude Code desde la carpeta extraída**

```sh
python -I scripts/setup_bridge.py --client claude
```

Instala `bridge-local@cesarriat-local` con un MCP local. El catálogo de GitHub ofrece `bridge-onboarding` para orientación, sin servidor. [Pasos y permisos](deploy/setup-plan.json).

**Alcance verificado.** Codex CLI en Linux descubrió las cinco herramientas locales. El autor reportó una instalación en Linux con Claude Code 2.1.346, una Skill y un servidor MCP. Queda verificar la sesión autenticada de Claude y la instalación en Windows. Conectar un Dot y un Artifact en la nube requiere autorizar cada conexión por separado. [Piloto privado](docs/PUBLICATION-PILOT.md).

**Empresas.** Usá una instancia de la organización con identidad, permisos por proyecto y auditoría. La [arquitectura empresarial](docs/CONNECTED.md) está en evaluación. Conservá los datos reales fuera del piloto.

[Captura del aviso real](assets/evidence/dot-mcp-event-live-2026-12-11.webp) · [Guía técnica y pruebas](docs/GUIDE.es.md) · [Hoja de ruta](docs/DISTRIBUTION.md)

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

## Casos de uso — de lo implementado a lo potencial

### 1. Arandu Legal · piloto sintético

Si un organismo cambia la página donde publica una norma paraguaya, el Dot puede proponer una nueva fuente. Un revisor comprueba el documento, la fecha y su vigencia antes de que el Artifact lo use en una explicación con citas. El ensayo empleó un documento ficticio. Una noticia solo sirve como pista.

### 2. Outfit IA · integración propuesta

Al [asistente de vestuario](https://github.com/All-Aideas/outfit) le falta una prenda para completar un conjunto. Con permiso, comparte categoría, presupuesto y mercado. El Dot propone ofertas con precio, moneda, fecha y enlace. El usuario elige cuáles simular en el Artifact sin enviar fotos del placard ni comprar automáticamente.

### 3. English Journey · piloto en vivo

El alumno acierta *iron out* y *phase out*. Los ocho verbos restantes vuelven en frases nuevas, junto con *flag up* y *step in*. Se conserva el resumen aprobado, sin compartir respuestas personales. Para ampliar el material, usar ejercicios originales y fuentes con derechos de reutilización comprobados.

### 4. Ventas sin documentación · propuesta

“¿Cuánto vendimos por sucursal el mes pasado, descontando devoluciones?” El Dot propone un diccionario a partir de esquemas y ejemplos autorizados. Una persona valida qué significa una venta neta. El Artifact genera una consulta SQL parametrizada para revisar. La ejecución requeriría una conexión de solo lectura y límites de filas.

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

## Documentación y comunidad

- [Instalar la Skill o el plugin](docs/INSTALL.md) · [Guía secundaria, pruebas y ejemplos completos](docs/GUIDE.es.md)
- [Arquitectura](docs/ARCHITECTURE.md) · [Evidencia](docs/EVIDENCE.md) · [Próximos pasos](docs/DISTRIBUTION.md) · [Bitácora](docs/ENGINEERING-LOG.md)
- [Sugerir una mejora](https://github.com/cesarriat/dot-artifact-bridge/issues) · [Contribuir](CONTRIBUTING.md) · [César Riat](https://cesarriat.com) · [MIT](LICENSE)
