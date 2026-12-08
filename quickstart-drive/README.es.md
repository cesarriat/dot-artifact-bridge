# Probar el flujo con conectores (sin servidor)

**Legacy manual demo / Demo manual anterior:** prefer the [new portable kit](../kit/README.md) for canonical records.

[English](README.md) · [Contrato completo](../docs/SPEC.md) · [Piloto verificado](../docs/EVIDENCE.md)

Demostración manual con tu propio Dot y Artifact elegibles. No es un almacén seguro. Cinco minutos es un objetivo, no tiempo medido; la autorización puede demorar. El piloto original usó un validador local para generar IDs; la demo manual usa un sobre de prueba, no registros del protocolo productivo.

1. Creá una hoja de prueba nueva. Copiá el [prompt de preparación](setup.md) a un asistente conectado o creá las cinco pestañas con sus encabezados. Elegí un desafío nuevo e impredecible. Mantené acceso restringido a identidades autorizadas. Si falla la escritura, informá el error exacto sin ampliar permisos.
2. Pegá el [prompt del Dot](dot.md) con URL y desafío. Comprobá que haya un candidato pendiente en Inbox. Si no puede escribir, debe informar el bloqueo.
3. Revisá personalmente los ejercicios, aprobá solo si corresponde y copiá el JSON a Published según las [instrucciones de revisión](setup.md). La IA que propone no se aprueba sola.
4. En Claude creá un Artifact diagnóstico independiente mediante el [prompt del Artifact](artifact.md) y autorizá Sheets si corresponde. Actualizá, resolvé un ejercicio, verificá el nuevo recibo en Feedback. Pedile al Dot que lea y confirme el recibo con el mismo desafío nuevo.
5. Confirmá Inbox, Published y Feedback por separado. Cambiá el desafío y refrescá para comprobar actualización. No es automático. Para validación determinista y hashes canónicos, usá el [demo local](../README.es.md#inicio-rápido) y [contrato](../docs/SPEC.md).

No difundas la URL de prueba, credenciales ni datos personales. Podés usar el [ejemplo original](../examples/english-phrasal-pack.json).

Otro proyecto: [Arandu sintético](arandu.md).
