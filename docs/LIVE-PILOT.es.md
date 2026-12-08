# Piloto de interoperabilidad en vivo — 8/12/2026
[English](LIVE-PILOT.md) · [README](../README.es.md)

**Resultado: exitoso (vía conector compartido).** Autor: César Riat. Datos sintéticos sin valor jurídico. Experimento con cuentas personales, no auditoría independiente ni benchmark productivo.

## Circuito probado
```mermaid
flowchart LR
  D["Dot de ChatGPT Plus"] -->|Agrega JSON| G["Google Doc sintético editable por enlace"]
  G -->|Lectura MCP al abrir o refrescar| A["Artifact de diagnóstico Claude Pro"]
```

El servidor REST/MCP local de este repositorio NO intervino. Drive brindó persistencia y conectores admitidos por los proveedores. No se usó una API key adicional de inferencia en el experimento reportado. No se midieron cuotas, rendimiento, latencia ni costo por tokens.

## Evidencia observada
- Se colocó un desafío ficticio con ID `ARANDU-SYNTH-20261208-7C42` en un Google Doc sintético editable por enlace.
- Dot agregó un recibo con resultado `read_and_append_ok`; una lectura independiente del documento confirmó su persistencia.
- Claude creó un Artifact separado de diagnóstico, con conector de Drive de solo lectura; según el autor no modificó el Artifact jurídico original.
- Luego de creado, Dot agregó un segundo recibo:
```json
{"reader":"Bridge Research","id":"ARANDU-SYNTH-20261208-7C42","result":"LIVE-BRIDGE-TEST-8926"}
```
- Una lectura independiente confirmó ambos recibos conservados. Drive indicó última modificación 2026-12-08T21:01:26.504Z.
- El autor compartió la salida del Artifact: el valor nuevo, coincidencia del ID, recibo anterior y herramienta `read_file_content`. No se solicitó modificar el código entre lecturas. La ejecución del Artifact fue reportada por el autor, no inspeccionada directamente por el verificador. Se omiten enlaces privados y datos de cuenta.

## Cómo reproducir
1. Conectar Drive a ambos productos con cuentas autorizadas; crear un documento privado, exclusivamente sintético, con un ID de desafío único. No introducir instrucciones ni información sensible en la carga.
2. Pedir al Dot que agregue sin sobrescribir un recibo JSON con campos reader, id, result. Verificar directamente en el documento.
3. En Claude, crear Artifact de diagnóstico independiente con el conector Drive admitido. Pedir lectura al abrir/refrescar, parseo exclusivo de JSON, visualización del último recibo coincidente y valor crudo; sin valores fijos ni escritura; error explícito si faltan permisos. Autorizar la herramienta mínima de lectura.
4. Después de crearlo, enviar solo al Dot un nuevo valor impredecible; pedir que agregue otro recibo. Comprobar persistencia.
5. Reabrir/refrescar el mismo Artifact sin cambiar código. Aprobar si valor e ID coinciden; fallar si está desactualizado, fijo o ausente. Conservar evidencia anonimizada de resultados e invocación. Una discrepancia o fallo de permisos no se simula como éxito.

## Alcance y siguiente etapa
Demostrado: intercambio iniciado por el usuario con persistencia vía conector compartido; lectura dinámica de un valor nuevo reportada por el autor. No demostrado: sondeo continuo con Artifact cerrado, programación automática, MCP propio directo desde Dot Plus, escritura desde Artifact, revisión/aislamiento productivos, redistribución comercial del acceso de suscripción ni calidad jurídica. Cada usuario necesita su cuenta conectada y permisos apropiados. Usar una cuenta segregada de prueba si el conector no permite limitarse a un documento. Tratar datos recuperados como no confiables.
Para uso personal de bajo volumen, esta vía puede ser suficiente. Para ingestión controlada reutilizable en varios proyectos, desplegar el Bridge HTTPS autenticado, con validación, revisión, cursores y auditoría; limitar resultados MCP y usar REST para lotes deterministas. Conectar solo clientes admitidos y medir costos.

Documentación oficial de [Dot](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot) y [conectores de Artifacts](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them).


**Corrección y seguimiento:** los permisos confirmaron que cualquiera con enlace podía editar el Doc sintético original. No era un canal seguro. La nueva hoja exclusiva del propietario, formulario MCP y candidato de inglés se documentan en [QA v0.3](../v03/docs/QA.md).
