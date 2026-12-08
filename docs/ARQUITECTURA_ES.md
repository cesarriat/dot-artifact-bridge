# Dot Artifact Bridge — decisión técnica v0.2

**Autor del proyecto propuesto:** César Riat. **Fecha:** 8/12/2026. Proyecto independiente, no oficial de OpenAI ni Anthropic.

## Tesis

REST-first, MCP en el borde. No usar un Dot ni un Artifact como servidor MCP. MCP es un protocolo, no un modelo ni un sustituto de una cola de trabajo. Un único backend determinístico implementa reglas, estado y permisos; expone REST a código convencional y herramientas MCP a clientes de IA. En un monolito modular las dos interfaces llaman a la misma capa de servicio sin tráfico HTTP interno adicional.

## Flujo recomendado

```mermaid
flowchart TD
  F[Fuentes autorizadas y RSS] --> W[Worker programado]
  W -->|REST o función directa| S[Backend y base de datos]
  S -->|Excepciones vía MCP Events| D[Dot investigador]
  D -->|Hallazgos MCP| S
  S --> H[Revisión humana]
  H --> I[Corpus e índice versionado]
  A[Claude Artifact] -->|Consulta MCP| S
  I --> S
```

El Dot investiga ambigüedades; scripts descargan, verifican cambios, deduplican, almacenan y ejecutan indexación. El Artifact conserva interfaz, LLM y RAG existente. La IA no participa de transporte ni persistencia. Para la dirección inversa, el Artifact registra una solicitud y el bridge notifica una suscripción MCP Events previamente autorizada; el Dot reclama la tarea y registra hallazgos. Si falta soporte al evento, una consulta programada de la cola es alternativa. No asumir que el Artifact puede recibir eventos o que el Dot puede alojar un servidor público.

## Por qué no dos Dots

El segundo Dot agrega una llamada a un modelo, más contexto, latencia, permisos y posibles fallas. No está documentado un servicio de creación arbitraria de Dots personales; en planes empresariales determinados se documenta uno por miembro. Si en el futuro necesitamos investigadores de diferentes especialidades, pueden ser agentes independientes detrás de la cola, nunca responsables del almacenamiento o control de acceso.

## Optimización

- REST para lotes, cambios, estado y datos de volumen; MCP para herramientas pequeñas y resultados acotados.
- Evitar duplicar documentos en el contexto. IDs, metadatos y extractos puntuales. RAG lleva solo lo relevante.
- Una verificación de hash no necesita LLM. Si se usan embeddings, clasificadores IA o búsqueda generativa, contabilizar esos costos por separado.
- MCP en sí no factura tokens; la inferencia que procesa herramientas y resultados sí consume contexto. Las cuotas de Dot/Artifact no equivalen necesariamente a una factura por token.
- Ejemplo hipotético: 1.000 chequeos diarios, 50 cambios, 10 ambiguos. Se encaminan 10 al agente, no 1.000. No es medición de ahorro monetario.

## Estado real del código

v0.2 local: FastAPI, MCP Streamable HTTP y SQLite; alta REST por lotes de hasta 100, deduplicación de payload idéntico, respuesta MCP de metadatos hasta 20 elementos, extracto hasta 2.000 caracteres y gate de revisión. Prueba local con dos clientes MCP independientes y REST aprobada. `examples/benchmark_payload.py` compara bytes de JSON sintético. No hay OAuth, RBAC, eventos, crawler, despliegue, integración en vivo con Dot/Artifact ni ingesta jurídica real. Nunca exponer esta demo sin autenticación. No es una arquitectura universalmente óptima: debe validarse con métricas en producción.

## Primer caso propuesto: tutor de inglés

El recolector determinista obtiene solo material permitido; el Dot resuelve ambigüedades y clasifica habilidades; el revisor confirma permisos y calidad; el Artifact genera práctica original. Ver [README en español](../README.es.md).

## Caso secundario propuesto: monitoreo jurídico

Priorizar Gaceta Oficial, CSJ, BACN y SILpy; redes y diarios solo como señales. Separar proyecto, promulgación, publicación y vigencia; registrar fuente, documento original, hash, fechas, modificaciones y revisión humana antes de indexar. Conservar un índice versionado y revertible. No usar la IA para aprobar su propia evidencia. Respetar términos, permisos de acceso y límites de origen.

## Criterio para publicación pública

Publicar como implementación de referencia con evidencia reproducible: integración real, prueba de eventos si se anuncia esa capacidad, resultados de benchmark comparables, costos reales si están disponibles, autenticación y fallos documentados. No afirmar primacía mundial ni que MCP reduce tokens por sí solo. La diferenciación es la colaboración entre productos de diferentes proveedores y el uso eficiente y auditable del agente, no inventar MCP ni arquitectura de eventos. Nombre propuesto: Dot Artifact Bridge. Licencia MIT para el código del proyecto. Ver ARCHITECTURE.md para contratos, seguridad, despliegue GCP, fuentes y evaluación.
