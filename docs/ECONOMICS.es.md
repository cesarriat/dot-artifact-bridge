# Justificación económica — REST primero, razonamiento selectivo

Precios de referencia al 08/12/2026. USD, facturación mensual, antes de impuestos. **Comparación de suscripciones**, no costo total medido ni cuotas equivalentes.

| Configuración | USD/mes | USD/año | Ahorro vs USD 100/mes |
|---|---:|---:|---:|
| Un plan de USD 20 (ChatGPT Plus o Claude Pro) | 20 | 240 | 80% |
| Dos planes de USD 20 + Bridge, sin hosting | 40 | 480 | 60% |
| Dos planes + hosting hipotético USD 10 | 50 | 600 | 50% |
| Una suscripción de USD 100 | 100 | 1.200 | 0% |
| Plan de USD 100 + otro de USD 20 | 120 | 1.440 | -20% |
| Una suscripción de USD 200 | 200 | 2.400 | -100% |

A USD 40/mes se ahorran USD 720/año frente a USD 100/mes y USD 1.920/año frente a USD 200/mes en suscripciones. Un solo plan de USD 20 es más barato si alcanza. Los planes superiores tienen capacidades y límites diferentes; algunos ofrecen créditos API elegibles. No existe una bolsa común de tokens. Las suscripciones personales no son APIs ilimitadas para backends: la facturación API es separada. La arquitectura no elude cuotas ni condiciones de uso. Dot está incluido en Plus para cuentas/regiones elegibles; MCP personalizado completo en ChatGPT web tiene elegibilidad separada (Business/Enterprise/Edu). Producción puede requerir API, infraestructura y revisión pagadas.

## Comparación con un sistema basado exclusivamente en API

Costo total híbrido mensual = suscripciones + alojamiento/almacenamiento + API/herramientas medidas (si aplica) + monitoreo/revisión humana + red/mantenimiento. Costo total API-only = tokens de entrada/salida/herramientas + infraestructura + revisión/mantenimiento. Ninguno gana siempre. Una API de bajo volumen puede costar menos que las suscripciones; enviar todas las páginas a un LLM a gran escala puede encarecerlas. REST y MCP no cobran tokens LLM por sí mismos; el contexto y la inferencia sí. Un sistema basado exclusivamente en APIs también puede aplicar la misma arquitectura selectiva.

Ejemplo **hipotético, no medido**: 100 registros/día × 30 días = 3.000 registros. Supongamos 4.000 tokens de entrada y 500 de salida por registro. LLM en todos: 12 M entrada y 1,5 M salida. Si solo 10% requiere análisis tras filtrar determinísticamente: 1,2 M entrada y 0,15 M salida, sin contar overhead ni otras inferencias. Reducción del 90% de tokens en esta etapa hipotética, no del costo total. Con tarifas P_in/P_out en USD por millón de tokens, comparar 12×P_in+1,5×P_out contra 1,2×P_in+0,15×P_out, más herramientas, infraestructura y revisión. No confundir bytes con tokens.

Punto de equilibrio frente a USD 100/mes: dos planes de USD 20 dejan margen de USD 60/mes para costos adicionales antes de alcanzar USD 100 (suponiendo costos restantes iguales); con hosting hipotético de USD 10 quedan USD 50. Comparar trabajo equivalente en calidad y volumen. Medir llamadas al modelo, tokens reales de entrada/salida/caché, herramientas, latencia, registros aprobados, falsos negativos, horas de mantenimiento, disponibilidad y costo por registro aprobado; en derecho medir también exactitud y cobertura de fuentes.

Fuentes: [ChatGPT Plus](https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus), [precios ChatGPT](https://chatgpt.com/pricing), [precios Claude](https://claude.com/pricing), [facturación API OpenAI](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform), [Claude Pro/API](https://support.claude.com/en/articles/8325606-what-is-the-pro-plan), [Dots](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot), [elegibilidad MCP personalizado](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt). Verificar vigencia antes de contratar.

## Comparación de soluciones completas
La matriz de capacidades y costos de Solo Dot, Solo Artifact, ambos con Bridge, licencia premium, API propia y Script + Artifact está en el [README principal](../README.es.md#por-qué-combinar-dot--bridge--artifact). Con el mismo costo de inferencia unitario, el beneficio del filtro selectivo es reutilizable también en un sistema API-only; los USD 40 no compran una API ni garantizan cuotas suficientes. Si el modelo cobra por millón de tokens, se necesita el consumo real, no una extrapolación del precio de la licencia. El costo de oportunidad incluye horas humanas de mantenimiento y revisión, especialmente en aplicaciones legales.
