# Decisiones de revisión local

## Criterios de aceptación

- El emisor consulta por proyecto e ID sin reenviar la propuesta. Recibe ID, estado, fechas UTC y secuencia local. No recibe valores, permisos de decisión ni información de otros proyectos.
- Solo la persona confirma en la ventana. Cancelar deja la propuesta pendiente. Rechazar bloquea la publicación. La aprobación crea exactamente una publicación local. El cliente destino confirma por separado si la aplicó.
- La ventana en español e inglés muestra los tres totales sin el límite de 50 de la bandeja y permite revisar decisiones anteriores con fecha, estado y valores, sin volver a decidir.
- Las pruebas usan almacenes temporales. Los flags sólo guardan nombre de función, etapa y tipo de error. Nunca incluyen ID, valores, rutas, contenido de errores ni datos de una cuenta.

## Recorrido de la demo

Desde la raíz del repositorio, con Python 3.12 y Tk, entrá en `review-ui` y ejecutá `python -m revisar_propuestas --demo-budget --lang es`. Usá `--lang en` para iniciar en inglés. El ejemplo arranca con dos decisiones simuladas y una propuesta pendiente. Al cerrar se elimina la base temporal.

| Importe de ejemplo | Estado inicial | Resultado |
|---|---|---|
| USD 12.500 | Rechazada | Queda en Historial, sin secuencia de publicación. |
| USD 1.250 | Aprobada | Aparece en Publicadas con secuencia 1. |
| USD 850 | Pendiente | Probá cancelar, volver a seleccionar y confirmar el rechazo o la aprobación. |

Para comprobar el recorrido del dato, descargá [bridge.html](bridge.html) y abrilo localmente. Pulsá **R**, elegí **Proponer** y después **Lectura por lote**. El camino pasa por la aprobación. Desde **Rechazada** solo se llega al historial. Cada nodo enlaza el código de la revisión [23f7fc8](https://github.com/cesarriat/dot-artifact-bridge/tree/23f7fc80f914987fc99876aa88b12238540910df).

El [modelo editable](bridge.workflow.json) usa [Archify](https://github.com/RiantRedwood/Archify/tree/73aaa0696e8f72c232ea710e6fa94fd953f3e773/archify) con perfil `showcase`. Incluye [licencia](ARCHIFY-LICENSE) y [avisos](ARCHIFY-NOTICES.md).

## QA por función

Desde la raíz del repositorio, ejecutá `python scripts/qa_decisions.py` para regenerar la [matriz](../MATRIZ.md) desde las anotaciones de las pruebas. Con `--check` comprueba si la matriz está al día sin reescribirla. En Linux sin pantalla, usá `xvfb-run -a python scripts/qa_decisions.py --check`.

- `qa/flags.json` resume resultados por función. Un error o una prueba omitida devuelve un código distinto de cero.
- `qa/recorrido.log` registra pasos de las funciones del almacén durante la prueba. Las pruebas negativas provocan errores intencionales. El informe final indica si esos casos se resolvieron como se esperaba.
- Cada ejecución reemplaza ambos archivos locales. Usá `--output` para elegir otra carpeta. La aplicación normal no genera la traza salvo que definas `BRIDGE_QA_DIR` con una carpeta ya creada.
