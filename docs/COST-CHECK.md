# ¿Qué alternativa conviene para un proyecto?

Separá el gasto que ya pagás del gasto que desaparecería si cambiaras de opción. Si mantenés dos planes de USD 20 y no hay extras, son USD 40 mensuales y agregar otro buzón cuesta USD 0 adicionales en suscripciones. Si podrías cancelar uno, la diferencia evitable es USD 20. Son ejemplos antes de impuestos. Los límites y el tiempo de operación también importan.

| Alternativa | Qué sumar al mes | Qué debe cubrir |
|---|---|---|
| Dos planes | Ambos planes, extras y operación | Búsqueda, traslado, revisión y destino |
| Solo Claude, con tareas o Duet si está disponible | Plan necesario, extras y operación | Las mismas fuentes, calidad y frecuencia sin el Dot |
| API | Tokens facturables, herramientas, alojamiento, mantenimiento y planes que se conservan | Igual cobertura, fiabilidad y destino |

## Registro de siete días sin repetir pilotos

1. Tomá las ejecuciones normales. Para cada proyecto registrá fecha, fuentes previstas y consultadas, avisos únicos útiles, falsos positivos, duplicados, fallos y minutos humanos. Separá consultas al Artifact del monitoreo y la sincronización. Una fuente inaccesible es una incidencia.
2. Guardá el consumo observado de los planes y los extras. Si hay actividad ajena al proyecto, identificá el dato como compartido. Un porcentaje de cuota no equivale a tokens.
3. Para API usá solo datos facturados o escenarios explícitos. Calculá entrada y salida por millón, caché según tarifa y búsquedas por mil. Evitá contar dos veces contenido de búsqueda incluido. Anotá modelo, fecha, fuente de precios y supuestos. [OpenAI](https://openai.com/api/pricing/) · [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing).
4. Compará costo por aviso útil y cobertura equivalente. Si hay cero avisos, informá costo por fuente revisada y errores. Separá costo total y marginal. Si falta una alternativa medida, indicá «estimación». No contrates servicios ni hagas llamadas pagas sin autorización.

El precio de lista de una API no revela el costo interno del proveedor ni permite demostrar un subsidio.

## Cómo reproducir el ejemplo del README

La tabla conserva la base ilustrativa de USD 106 para dos proyectos. Las partidas detalladas suman USD 105,26, una diferencia de USD 0,74 respecto de la base elegida. Los supuestos asignan USD 68,40 y 33,30 al monitoreo, USD 0,36 al traslado y USD 3,20 a la actualización. Son supuestos del ejercicio, sin facturación API observada.

- Multiplicá USD 106 por el volumen relativo. Restá USD 40 para obtener la diferencia potencial. El cruce teórico ocurre en 40 / 106 ≈ 37,7 %. Al cambiar modelo, caché, frecuencia o límites, recalculá.
- Si conservarías los dos abonos en cualquier alternativa, sumalos en ambas o excluilos de ambas. Compará entonces el gasto incremental incluyendo extras.
- El escenario de implementación calcula (40 − 4) × USD 30 = USD 1.080 por única vez. Antes de presupuestar, igualá alcance, seguridad, soporte y requisitos de disponibilidad.
- Los 15 y 3 mensajes implican 80 % menos intervenciones en el segundo caso. No extrapolar dos experiencias a todos los clientes.
