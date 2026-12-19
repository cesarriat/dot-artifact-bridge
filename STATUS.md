# Dot Artifact Bridge · Estado para retomar

**Actualizado el 19 de diciembre de 2026** · [Base revisada](https://github.com/cesarriat/dot-artifact-bridge/commit/034640686a69e279ebad2f81b6828902bf602a2e) · [Inicio para usuarios](START-HERE.md) · [Plan técnico](docs/DISTRIBUTION.md) · [Evidencias](docs/EVIDENCE.md)

**Prioridad actual · punto 5.** Conectar un Dot de ChatGPT y un Artifact de Claude con un proyecto elegido por el usuario. La distribución local para Windows está publicada. La conexión automática de ambos servicios desde ese instalador sigue pendiente.

## Qué está hecho y qué demuestra

| Entrega | Evidencia y límite |
|---|---|
| Piloto privado v0.7 | [Resultado reportado por el operador](docs/EVIDENCE.md) con datos sintéticos. El Dot propuso, el usuario aprobó, el Artifact leyó y devolvió un resumen. Al aprobarlo, el Dot recibió el evento sin otro pedido y leyó la secuencia 2. [Procedimiento](docs/PUBLICATION-PILOT.md). |
| Puntos 1 a 4 · instalación local | [Bridge Projects 0.1.0 para Windows x64](https://github.com/cesarriat/dot-artifact-bridge/releases/tag/bridge-projects-v0.1.0) incluye MCP, Skill y Revisar propuestas. [Descarga sin cuenta](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50214755974). Sin firma digital. |
| Pruebas del instalador | [33 pruebas en Linux y 33 en Windows](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50214390895). Instalación, prueba interna y desinstalación en Windows de GitHub. Clientes de IA simulados. Falta evidencia con las apps reales desde este paquete. |
| Distribución | [Catálogo propio de Claude Code](.claude-plugin/marketplace.json) con `bridge-onboarding`. GitHub distribuye los archivos. No consta envío ni aprobación en los directorios oficiales de Anthropic u OpenAI. El complemento privado del piloto es otra instalación. |

## Próxima sesión

- [ ] **César · primera experiencia local.** Si ya instalaste, retomá desde la primera acción que falte. Abrí Bridge Projects, conectá un cliente disponible y reinicialo. En ese cliente pedí que busque tu proyecto. Si no existe, probá con Radar de eventos de IA. Proponé un dato ficticio, decidí en Revisar propuestas y consultá lo publicado. Anotá cliente, tiempo, pasos y primer bloqueo. Una lectura local solo acredita ese cliente.
- [ ] **Desarrollo · punto 5.** Reutilizar lo probado en v0.7. Seguir la sección 5 del [roadmap](docs/DISTRIBUTION.md). Detectar por separado el acceso del Dot y del Artifact. Vincular el proyecto y una copia del destino. Mantener la aprobación humana, el aislamiento por proyecto y la entrega sin duplicados. No pedir claves por chat ni usar credenciales de administración.
- [ ] **Cierre del punto 5.** Registrar desde la instalación nueva una propuesta del Dot, la aprobación humana, el recibo del Artifact y la respuesta pendiente. Tras aprobar la respuesta, comprobar que el Dot recibe un solo aviso y lee el registro correcto. Documentar cliente, versión, proyecto ficticio, secuencia y tiempos sin secretos. Si falta un tramo, indicar cuál. No inferir acceso remoto del estado «Conectada» del escritorio.
- [ ] **Experiencia y economía.** Elegir dos o tres casos entre English Journey, Outfit IA y Radar de eventos. Comparar la misma tarea con Dot solo, Claude solo, ambos manualmente, Bridge y API. Medir tiempo, operaciones, cuotas, infraestructura y costo mensual adicional con y sin suscripciones previas. Separar mediciones de estimaciones.
- [ ] **Presentación.** Grabar 60–90 segundos de uso real. Identificar por separado el piloto privado, el instalador público y lo que siga pendiente. Preparar el texto de difusión.

## Después

6. Simplificar los README conservando los ejemplos, la comparación económica y los GIF.
7. Evaluar primero el directorio de Claude y la elegibilidad de OpenAI. Guardar evidencia de cada envío y distinguirlo de la aprobación. Mantener la descarga directa.
8. Evaluar firma digital y requisitos de SignPath.
9. Preparar instalador unificado para Mac. Hoy existe la [ventana independiente para Apple Silicon](https://github.com/cesarriat/dot-artifact-bridge/releases/tag/review-ui-v0.1.0).
10. Dejar la miniweb y la arquitectura empresarial para otra etapa.

## Cómo mantener este archivo

Al retomar, comparar esta fecha con los cambios posteriores de `main` y la evidencia disponible. No pedir que se repitan los pilotos de Sheets, eco, evento manual ni el circuito sintético v0.7 para reconstruir contexto. Si aparece una regresión, aislar el paso afectado.

Al cerrar una tarea, actualizar aquí fecha, estado, enlace a la evidencia, alcance y próximo paso. Marcar por separado lo observado, lo reportado por el operador y lo pendiente. Si algo no se pudo comprobar, dejarlo explícito. Mantener los detalles históricos en la bitácora.
