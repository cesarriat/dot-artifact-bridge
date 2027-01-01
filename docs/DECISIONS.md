# Decisiones de revisión local

## Criterios de aceptación

- El emisor consulta por proyecto e ID sin reenviar la propuesta. Recibe ID, estado, fechas UTC y secuencia local. No recibe valores, permisos de decisión ni información de otros proyectos.
- Solo la persona confirma en la ventana. Cancelar deja la propuesta pendiente. Rechazar bloquea la publicación. La aprobación crea exactamente una publicación local. El cliente destino confirma por separado si la aplicó.
- La ventana en español e inglés muestra los tres totales sin el límite de 50 de la bandeja y permite revisar decisiones anteriores con fecha, estado y valores, sin volver a decidir.
- Las pruebas usan almacenes temporales. Los flags sólo guardan nombre de función, etapa y tipo de error. Nunca incluyen ID, valores, rutas, contenido de errores ni datos de una cuenta.
