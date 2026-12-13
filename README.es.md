# Dot Artifact Bridge

[![English](https://img.shields.io/badge/Language-English-blue)](README.md)
[![Licencia](https://img.shields.io/badge/Licencia-MIT-green)](LICENSE)
[![Contribuir](https://img.shields.io/badge/Contribuir-Pull%20requests-purple)](CONTRIBUTING.md)
[![Comunidad](https://img.shields.io/badge/Comunidad-Comentarios-orange)](https://github.com/cesarriat/dot-artifact-bridge/issues)
[![Web](https://img.shields.io/badge/Autor-C%C3%A9sar%20Riat-black)](https://cesarriat.com)

Un Dot prepara ejercicios de inglés. Practicás en un Artifact de Claude y, con tu permiso, el resultado vuelve al Dot para preparar la próxima práctica. El Bridge guarda las propuestas y separa la revisión humana de la publicación.

![Diagrama animado del intercambio](assets/bridge-flow-es.gif)

## English Journey en la práctica

En la primera sesión acertamos **2 de 10**. Tras aprobar el resumen, el Dot creó ocho ejercicios con frases nuevas para los verbos fallados y agregó dos verbos. El Artifact importó el refuerzo. Este recorrido usó una hoja privada de Google Sheets.

| Recorrido | Evidencia disponible |
|---|---|
| [Ejercicios adaptativos](docs/EVIDENCE.md) | Piloto personal en vivo con Sheets. |
| [Dot → Bridge → Artifact → Dot](docs/CROSS-VENDOR-PILOT.md) | Intercambio MCP privado con datos sintéticos y dos aprobaciones. |
| [Aviso autónomo del Dot](assets/evidence/dot-mcp-event-live-2026-12-11.webp) | El operador emitió un evento de prueba. El Dot avisó sin sondeo. |
| [Aprobación → evento → Dot](docs/PUBLICATION-PILOT.md) | Probado con receptor simulado. Falta observar la reacción real al aprobar. |
| [Edición para equipos](docs/CONNECTED.md) | Alfa con PostgreSQL. Identidad y receptor externos simulados en las pruebas. |

## Cómo empezar

**Para probar English Journey sin montar un servidor**, abrí el [kit de Google Sheets](kit/README.md). Necesitás una hoja privada y acceso autorizado a Drive en ChatGPT y a Sheets en Claude. El kit incluye la plantilla de datos, Apps Script y las instrucciones para ambos clientes. Usá datos ficticios y conservá el acceso restringido.

**Si desarrollás**, cloná el repositorio y ejecutá esta demo desde la raíz con Python 3.12 en un entorno virtual. La base es temporal y la revisión está simulada.

```sh
python -m pip install -e ".[test]"
python examples/run_local_demo.py
```

La demo debe mostrar una publicación con diez ejercicios y confirmar que no hay duplicados. [Ejemplos REST y MCP locales](docs/GUIDE.es.md#inicio-rápido).

## Cómo se conecta

```mermaid
flowchart TD
  D["ChatGPT · Dot"] -->|Propone| B["Bridge"]
  B --> R{"Revisión humana"}
  R -->|Aprobado| P["Publicación"]
  R -->|Rechazado| X["Sin publicar"]
  P --> A["Claude Artifact"]
  A -->|Resumen pendiente| B
  P -.->|Aviso al aprobar un resumen · en prueba| D
```

| Componente | Función |
|---|---|
| **Skill** | Enseña a la IA cómo utilizar el Bridge y seguir sus reglas. |
| **MCP** | Permite consultar información, enviar datos y ejecutar herramientas. |
| **REST** | Permite procesar datos masivamente sin necesitar un LLM para cada operación. |
| **Bridge** | Conserva los datos, valida, coordina y controla los permisos. |
| **Plugin o complemento** | Empaqueta las capacidades para que los usuarios puedan instalarlas fácilmente. |
| **MCP Events** | Permite activar procesos del Dot cuando sucede un evento compatible (piloto privado v0.6 en vivo verificado: webhook firmado y notificación autónoma). |

## Alcance y seguridad

El [complemento privado](docs/PUBLICATION-PILOT.md) usa el piloto SQLite v0.7 para la próxima prueba. El servidor genérico de la demo carece de autenticación y debe quedarse en localhost. La [Skill de conexión](distribution/skills/bridge-onboarding/SKILL.md) orienta a clientes con acceso autorizado. El ZIP del kit de Sheets corresponde a otro flujo. Todavía no hay un plugin público listo para instalar.

SHA-256 identifica el contenido. La revisión y los permisos determinan quién puede publicar. No pegues claves en el chat ni en un Artifact.

## Documentación y comunidad

- [Arandu Legal, Outfit, inglés, consultas de ventas y costos](docs/GUIDE.es.md)
- [Arquitectura](docs/ARCHITECTURE.md) · [Contrato](docs/SPEC.md) · [Evidencia](docs/EVIDENCE.md)
- [Próxima prueba y distribución](docs/DISTRIBUTION.md) · [Bitácora](docs/ENGINEERING-LOG.md) · [Cambios](CHANGELOG.md)
- [Informar un problema](https://github.com/cesarriat/dot-artifact-bridge/issues) · [Contribuir](CONTRIBUTING.md) · [César Riat](https://cesarriat.com) · [MIT](LICENSE)
