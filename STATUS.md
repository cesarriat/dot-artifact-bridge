# Dot Artifact Bridge · Estado para retomar

## Revisión de cierre · 01/01/2027 · 🟢 ChatGPT

Decisiones e historial. Cinco grupos de aceptación. La matriz de decisiones se mantiene generada por su comando original. No se probaron instaladores ni se publicó una versión. El control de cierre comprueba la base documental y ejecuta las pruebas registradas. No certifica la cobertura de todas las funciones. Pendiente integrar esta rama en la copia de trabajo.

## 1 de enero de 2027 · Recibos de revisión

El código y los paquetes de proyectos incluyen consulta por ID, historial local y totales. La ventana conserva la confirmación humana y el MCP solo publica lo aprobado. Se probaron los tres estados en almacenamiento temporal, errores de integridad, separación de proyectos, más de 50 filas e interfaz en dos idiomas. [Criterios y reproducción](docs/DECISIONS.md). Se agregaron la [demo temporal](README.es.md), la [matriz de QA](MATRIZ.md) y el [mapa de Archify](docs/bridge.html). La descarga estable 0.1.5 sigue sin cambios. No se probó una transferencia remota nueva.

**Base del 20 de diciembre de 2026** · [Base revisada](https://github.com/cesarriat/dot-artifact-bridge/commit/66343a5e63c1ad8cca8f82108d77c78bc24a9994) · [Inicio para usuarios](START-HERE.md) · [Plan técnico](docs/DISTRIBUTION.md) · [Evidencias](docs/EVIDENCE.md)

**Prioridad actual · punto 5.** Conectar un Dot de ChatGPT y un Artifact de Claude con un proyecto elegido por el usuario. La distribución local para Windows está publicada. La conexión automática de ambos servicios desde ese instalador sigue pendiente.

## Dos proyectos · 20 de diciembre de 2026

- [x] **Outfit IA · recepción exitosa.** La oferta ficticia de $1 enviada por el Dot llegó al buzón correcto para revisión humana. Prueba cerrada. El operador informó una ejecución programada posterior sin errores y sin interferencia con Arandu.
- [x] **Arandu Legal · tarea creada.** Un aviso aprobado, cero pendientes y ningún cambio necesario en destino según el operador. Primera ejecución diaria prevista para el 21 de diciembre a las 18:40 de Buenos Aires. Los cambios en el Artifact requieren autorización.
- [x] [Registro de ambos casos](docs/EVIDENCE.md#projects-2026-12-20) y comparación económica publicada en ambos README. El operador informó que configuró el registro del 21 al 27 de diciembre. Las estimaciones de tiempo humano y el consumo no observable deben quedar identificados.
- [ ] Observar las próximas novedades normales sin repetir ensayos. Distinguir traslado por horario, revisión y aplicación del cambio aprobado.
- [ ] **Decisión del titular.** Consultar en privado antes de incorporar una modalidad independiente del navegador y de la notebook. Mantener la versión local actual.
- [x] [Cuentas y permisos](docs/ASSISTED.md#cuentas) compartidos por los tres asistentes. [Comparación económica](docs/COST-CHECK.md). La guía no modifica el instalador ni otorga permisos.
- [ ] Firma pendiente de decisión del titular. [Referencia visual de Windows](docs/ASSISTED.md#firma-de-windows-pendiente-de-autorización-del-titular). No desactivar protecciones.

El [fallo de comparación del paquete](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50680940046) se corrigió normalizando los finales de línea al comparar texto en Windows. [Ejecución posterior exitosa](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50681067314).

## Resultado de uso asistido · 20 de diciembre de 2026

Historial aportado por el operador. Actualización 0.1.0 → 0.1.5 en Windows con datos conservados. Smart App Control bloqueó el instalador sin firma. El usuario desactivó esa protección en su equipo. **No reproducir esa acción**. La configuración del cliente no bastó. Un complemento local permitió consultar Bridge en Claude. Buzón de ocho campos, una publicación real aprobada y cero pendientes al cierre. Claude leyó el aviso del Dot desde el navegador y lo propuso. El Artifact no se modificó. La tarea programada se configuró después de esta sesión. Sigue pendiente la conexión directa entre ambos servicios.

**Reanudar sin reinstalar.** [Instalación asistida](docs/ASSISTED.md), [plantilla](templates/arandu-vigia.json) y complemento reconstruido según el historial. La [prueba en Windows Server](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50681067314) instaló la 0.1.5 pública, verificó reutilización y comprobó el ejecutable del complemento y sus seis herramientas. Probó decisiones simuladas ante protección activa o desconocida. Falta la firma digital, Windows 11 con protección activa y la importación del paquete reconstruido en una sesión de Claude. El ejecutable publicado no cambió. El asistente usa la versión fijada en el manifiesto estable, que se debe actualizar con cada release.

## Antecedente · Windows 0.1.5

El usuario informó que desde una conversación nueva se le ofreció 0.1.0, lo derivaron a Codex y no logró conectar su proyecto. [Guía vigente](START-HERE.md). Seguir en Claude y consultar `bridge_status` para conocer versión, configuración local y contadores. La conexión elegida espera la salida de Claude Desktop mientras Bridge siga abierto. No volver a solicitar capturas ni repetir los pilotos.

[Instalador y pruebas](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50660042348) en entornos de GitHub. Pasaron 42 pruebas y 54 subpruebas por sistema. La descarga pública sin sesión coincidió byte por byte con el ejecutable probado. Instalación y desinstalación de Windows, cliente MCP de prueba y configuración simulada. El uso asistido posterior se detalla arriba. Sigue pendiente el acceso remoto directo de ambos al mismo proyecto. Evitar presentar la instalación local como solución a ese bloqueo.

## Qué está hecho y qué demuestra

| Entrega | Evidencia y límite |
|---|---|
| Piloto privado v0.7 | [Resultado reportado por el operador](docs/EVIDENCE.md) con datos sintéticos. El Dot propuso, el usuario aprobó, el Artifact leyó y devolvió un resumen. Al aprobarlo, el Dot recibió el evento sin otro pedido y leyó la secuencia 2. [Procedimiento](docs/PUBLICATION-PILOT.md). |
| Puntos 1 a 4 · instalación local | [Bridge Projects 0.1.5 para Windows x64](https://github.com/cesarriat/dot-artifact-bridge/releases/tag/bridge-projects-v0.1.5) con MCP, guía y Revisar propuestas. Sin firma digital. |
| Pruebas del instalador | [33 pruebas en Linux y 33 en Windows](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50214390895). Instalación, prueba interna y desinstalación en Windows de GitHub. Clientes de IA simulados. Falta evidencia con las apps reales desde este paquete. |
| Distribución | [Catálogo propio de Claude Code](.claude-plugin/marketplace.json) con `bridge-onboarding`. GitHub distribuye los archivos. No consta envío ni aprobación en los directorios oficiales de Anthropic u OpenAI. El complemento privado del piloto es otra instalación. |
| Punto 5 · avance en código fuente | [Cola de publicaciones](src/dot_artifact_bridge/project_relay.py) por proyecto y comparación de inventarios suministrados por cliente. [8 pruebas nuevas](tests/test_project_relay.py) en Linux con transporte simulado. No está incluido en el instalador 0.1.0. |

## Identidad visual · 0.1.2

El [archivo original del autor](review-ui/assets/bridge-logo.webp) con fondo verde petróleo, nube, cierre y ráfaga naranja es la referencia. El [PNG de 256 px](review-ui/assets/icon.png) pesa 9729 bytes. El instalador de Windows y las ventanas comparten los íconos derivados. Para regenerarlos desde la raíz, usar `node review-ui/assets/make_icons.cjs` con ImageMagick. La actualización desde 0.1.0 requiere instalar la versión vigente.

[Compilación 0.1.2](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50649617281) aprobada en Linux y Windows. En Windows pasaron 36 pruebas, 54 subcasos y la instalación y desinstalación automáticas. [Descarga temporal de Actions](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50649617281/artifacts/17374674119), sin firma y pendiente de Release. La guía incluye [qué verificar con un Artifact existente](START-HERE.md#cómo-saber-si-ya-funciona-con-tu-artifact). No se validó acceso remoto con este instalador.

## Entrada desde un chat nuevo

[README en español](README.es.md) y [README en inglés](README.md) abren con el mensaje para Claude o ChatGPT antes de descargar. [Guía conversacional](START-HERE.md) con detección de acceso, ejemplo de Artifact existente, recuperación y traspaso entre sesiones. Se revisó el texto y los enlaces del repositorio. El primer intento del usuario falló. La corrección 0.1.5 queda pendiente de uso en Claude real.

[Compilación de 0.1.4](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50654161814) correcta en Windows y Linux con clientes simulados. Instalación y desinstalación verificadas en el entorno de Windows de GitHub. El ejecutable de Actions requiere iniciar sesión y esa compilación quedó superada por 0.1.5.

## Reanudar entre apps · 0.1.4 en código fuente

Al volver a la ventana de Bridge Projects se releen las conexiones y los proyectos sin instalar, conectar ni aprobar nada. La guía identifica por separado las apps configuradas y las disponibles para sumar. [Recorrido Claude → Codex](START-HERE.md). Prueba de ventana con clientes simulados en installer/tests/test_ui.py. La descarga pública 0.1.0 mantiene el ícono anterior.

[Original del autor](assets/Bridge-Cierre-Petroleo-9f866fb0.webp) con SHA-256 `9f866fb0fbdbbde609781d2345e096ec53fde3a7798a22f74f9ea4382760d934`. [PNG para complemento](assets/Bridge-Cierre-Petroleo-9f866fb0.png) idéntico al recurso de la ventana. El nombre incluye la huella para evitar confundir imágenes homónimas.

## Próxima sesión

[Segundo Artifact sin reinstalar](START-HERE.md) · [Criterios de entrada automática, aprobación y aplicación](docs/ASSISTED.md#comprobar-la-automatizacion). Registrar cada etapa por separado. La ausencia de cambios en el destino no demuestra una sincronización automática.

- [x] **Primera experiencia asistida reportada.** Reutilizar el buzón existente. La prueba no acredita integración autónoma.
- [x] **Guía de entrada y marca, en código fuente.** [Inicio](START-HERE.md), ambas Skills y sus paquetes contemplan Dot solo, Artifact solo, ambos, ninguno y datos desconocidos. [Guía de Windows](installer/bridge_setup/guide.py) con selecciones declaradas por el usuario, conteo local y mensaje para copiar. [Pruebas](installer/tests/test_guide.py). La versión 0.1.1 usó un diseño preliminar. [Compilación 0.1.1](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50627645867) aprobada en Linux y Windows. En Windows pasaron 36 pruebas y 54 subcasos. Instalación y desinstalación automáticas correctas. [Paquete temporal de Actions](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50627645867/artifacts/17366603103), pendiente de publicación como Release. La recomendación de cliente de esa versión fue reemplazada en 0.1.3. La 0.1.0 instalada no se actualiza sola.
- [x] **Punto 5 · base local.** [Decisión de transporte, alcance y pruebas](docs/DISTRIBUTION.md#transporte-para-proyectos). La aprobación y el alta en la cola son atómicas para proyectos vinculados. No se abrió ninguna conexión real.
- [ ] **Punto 5 · siguiente entrega.** Conectar el inventario a cada cliente real. Vincular una copia del Artifact con un proyecto elegido. Integrar la suscripción autorizada, el envío con destino verificado, la deduplicación al recibir y el recibo de aplicación. Agregar desconexión y renovación al instalador. Mantener la aprobación humana fuera del MCP.
- [ ] **Seguridad.** Antes de reconectar, confirmar la revocación de credenciales de administración usadas para pruebas. Usar solo una clave restringida. Si el túnel y el complemento privado de v0.7 no se reutilizan, retirarlos de la cuenta con autorización del titular.
- [ ] **Cierre del punto 5.** Registrar desde la instalación nueva una propuesta del Dot, la aprobación humana, el recibo del Artifact y la respuesta pendiente. Tras aprobar la respuesta, comprobar que el Dot recibe un solo aviso y lee el registro correcto. Documentar cliente, versión, proyecto ficticio, secuencia y tiempos sin secretos. Si falta un tramo, indicar cuál. No inferir acceso remoto del estado «Conectada» del escritorio.
- [ ] **Experiencia y economía.** Usar Arandu Legal y Outfit IA. Comparar la misma tarea con Dot solo, Claude solo, ambos manualmente, Bridge y API. Medir tiempo, operaciones, cuotas, infraestructura y costo mensual adicional con y sin suscripciones previas. Separar mediciones de estimaciones.
- [ ] **Firma en paralelo.** Evaluar elegibilidad para SignPath y preparar la solicitud con el titular. La solicitud y la firma siguen pendientes. Informar que el instalador actual carece de firma y respetar las políticas de cada equipo.
- [ ] **Presentación.** Grabar 60–90 segundos de uso real. Identificar por separado el piloto privado, el instalador público y lo que siga pendiente. Preparar el texto de difusión.

## Distribución

- [x] **6 · Portadas.** [Español](README.es.md) e [inglés](README.md) abren con la descarga, el alcance local y un ejemplo. Se conservaron los GIF, los cuatro casos y la comparación económica.
- [ ] **7 · Directorios oficiales.** [Requisitos revisados](docs/DISTRIBUTION.md#directorios-oficiales). Preparar la carpeta del plugin completo para Claude y validarla en el portal. En OpenAI falta confirmar elegibilidad para MCP local. Sin evidencia de envío ni aprobación. Conservar la descarga directa.

## Después

8. Preparar instalador unificado para Mac. Hoy existe la [ventana independiente para Apple Silicon](https://github.com/cesarriat/dot-artifact-bridge/releases/tag/review-ui-v0.1.0).
9. Dejar la miniweb y la arquitectura empresarial para otra etapa.

## Cómo mantener este archivo

Al retomar, comparar esta fecha con los cambios posteriores de `main` y la evidencia disponible. No pedir que se repitan los pilotos de Sheets, eco, evento manual ni el circuito sintético v0.7 para reconstruir contexto. Si aparece una regresión, aislar el paso afectado.

Al cerrar una tarea, actualizar aquí fecha, estado, enlace a la evidencia, alcance y próximo paso. Marcar por separado lo observado, lo reportado por el operador y lo pendiente. Si algo no se pudo comprobar, dejarlo explícito. Mantener los detalles históricos en la bitácora.
