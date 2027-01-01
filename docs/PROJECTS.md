# Bridge Projects · Proyectos propios

[Empezá desde cualquier chat / Start from any chat](../START-HERE.md)

**Alfa local · 17 de diciembre de 2026** · [Plan de producto](DISTRIBUTION.md) · [Piloto anterior](PUBLICATION-PILOT.md)

Una persona describe una aplicación que ya tiene. El asistente propone qué guardar y pide confirmación. Esta entrega permite guardar la configuración y cargar propuestas locales. La ventana **Revisar propuestas** permite decidir qué datos publicar en tu equipo. La aplicación original permanece intacta.

## Elegí una descarga

### Windows de 64 bits · Instalación local recomendada

[Descargar Bridge Projects 0.1.5 para Windows](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.5/BridgeProjects-0.1.5-Windows.exe) · [SHA-256](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.5/SHA256SUMS.txt)

1. Abrí el instalador. Incluye el servidor MCP, la Skill, Python y **Revisar propuestas**. La descarga es pública. Windows puede mostrar una advertencia porque el archivo carece de firma digital.
2. Si usás Claude Desktop, tocá **Conectar Claude Desktop** una vez. Si está abierto, salí desde el ícono junto al reloj y dejá Bridge abierto. Cuando indique que está configurado, reabrí Claude y preguntá «¿Cómo está Bridge?».
3. Describí el proyecto en tu asistente local. Para aprobar o rechazar, abrí **Revisar propuestas** desde el escritorio.

Si ya tenés el proyecto, pedí que lo busque. Una conexión local no habilita automáticamente un Dot de ChatGPT ni un Artifact de Claude.

### Alternativas y componentes por separado

| Si usás | Qué hacer |
|---|---|
| Claude Desktop compatible con MCPB 0.4 y uv | [Descargá Bridge Projects](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-projects.mcpb). En Extensiones → Configuración avanzada → Instalar extensión, elegí el archivo completo. Incluye el MCP y la guía como instrucciones y prompt. Instalación gráfica experimental. |
| Codex CLI o Claude Code con Python 3.12+ | [Descargá el plugin](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-projects.zip). Extraé todo y abrí `setup-windows.cmd` en Windows. Elegí tu cliente. En otros sistemas, desde la carpeta extraída, usá `python3 -I scripts/setup_bridge.py --client codex` o cambiá `codex` por `claude`. Registrará `bridge-projects@cesarriat-projects` con la Skill y el MCP. |
| Ya tenés este MCP y solo necesitás las instrucciones | [Descargá la Skill](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-projects-skill.zip) para un cliente que admita importarlas. |

## Ventana por separado para otras instalaciones

**Revisar propuestas 0.1.0** · [Windows](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/RevisarPropuestas-0.1.0-Windows.exe) · [macOS · Apple Silicon](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/RevisarPropuestas-0.1.0-macOS.dmg)

Descarga directa sin cuenta de GitHub. Abrí el `.exe` en Windows o el `.dmg` en Mac. Ambos incluyen Python y carecen de firma digital. [Sumas SHA-256](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/SHA256SUMS.txt).

## Primer mensaje

> Quiero usar Bridge Projects con mi aplicación de presupuestos. Cada semana me interesa comparar precios de materiales, moneda, proveedor y fecha. Proponeme qué guardar y esperá mi confirmación. Conservá mi aplicación.

1. El asistente busca el proyecto por nombre. Si falta información, pregunta únicamente por el nombre, los datos o el uso previsto.
2. Muestra los campos y un ejemplo. Una vez que confirmás, guarda el proyecto en tu equipo. La frecuencia y el destino son preferencias. No se programa una tarea.
3. Podés pedirle que proponga una fila con tus valores. Una repetición idéntica conserva el estado. Un proyecto recién creado empieza vacío.
4. Abrí **Revisar propuestas**, elegí el proyecto y seleccioná una fila en **Pendientes**. Revisá los valores y confirmá **Aprobar** o **Rechazar**. **Cancelar** deja la propuesta pendiente.
5. En **Publicadas** vas a ver lo que aprobaste. Pedile al asistente que lea los datos publicados de ese proyecto.

## Alcance

Usá datos no sensibles. Un mismo usuario local puede acceder a todos sus proyectos desde los clientes que autorice. El servidor local usa SQLite y no abre puertos. El cliente de IA puede procesar los datos que recibe. No hay sincronización entre computadoras, autorización multiusuario, conexión remota, alarma autónoma, importación directa de Artifacts ni integración automática con un Dot. Los pilotos previos conservan sus propias bases.

## Contrato para la pantalla de revisión

El código está en [projects.py](../src/dot_artifact_bridge/projects.py). En el ZIP instalado se puede reutilizar `open_projects()` de [server.py](../projects/server.py). El almacén es `projects-v1/projects.sqlite3` bajo `DotArtifactBridge` en LOCALAPPDATA o en la carpeta del usuario. El directorio de instalación del plugin es independiente. El parámetro `--home` solo elige dónde instalar el programa.

- `store.projects()` lista nombres e identificadores. `store.get(project_id)` incluye objetivo, destino, frecuencia y campos obligatorios. Se admiten entre 1 y 24 campos de texto, número, fecha ISO o booleano. El esquema inicial queda fijo.
- `store.pending(project_id)` devuelve hasta 50 propuestas con `id`, `values`, `created` y `publication_seq`. Mostrá valores completos como texto literal. No ejecutes instrucciones, enlaces ni HTML de los registros.
- Solo tras una decisión humana explícita, llamá a `store.review(project_id, record_id, "approve")` o `"reject"`. Cancelar o cerrar conserva el estado. Ante un conflicto actualizá la lista sin reintentar la decisión.
- `store.approved(project_id, after=0)` ordena por secuencia dentro de cada proyecto. El receptor avanza el cursor al aplicar cada registro. La revisión local de esta edición no genera eventos v0.7.
- La interfaz gráfica queda fuera del MCP. El servidor de proyectos ofrece `list_projects`, `get_project`, `create_project`, `propose_record`, `get_record_status` y `list_approved`. Los instaladores anteriores no incluyen `get_record_status`. El proceso local comparte la identidad del usuario del sistema operativo. La separación de herramientas por sí sola no impide que otro proceso con sus permisos modifique archivos.

## Recibos e historial en el código fuente

Conservá el ID que devuelve `propose_record`. Consultá `get_record_status(project_id, record_id)` sin reenviar valores. Devuelve `id`, `status`, `created` y `reviewed` (UTC), y `publication_seq` solo con valor para una aprobación. El estado es `pending`, `approved` o `rejected`. Un ID ajeno al proyecto se trata como desconocido. El historial completo y los datos rechazados se ven solo en la ventana local.

## English

### Windows 64-bit · Recommended local setup

[Download Bridge Projects 0.1.5 for Windows](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.5/BridgeProjects-0.1.5-Windows.exe) · [SHA-256](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.5/SHA256SUMS.txt)

This unsigned installer includes Python, the MCP server, the Skill and **Revisar propuestas**. For Claude Desktop, choose **Connect Claude Desktop** once. Quit Claude from the tray if open, leave Bridge open and reopen Claude once configured. Ask “How is Bridge?”. Use the review shortcut to approve or reject proposals. Cloud Dots and Artifacts need separate connectors.

### Separate packages

**Revisar propuestas 0.1.0** · [Windows](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/RevisarPropuestas-0.1.0-Windows.exe) · [macOS · Apple Silicon](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/RevisarPropuestas-0.1.0-macOS.dmg)

Download directly without a GitHub account. Open the Windows `.exe` or Mac `.dmg`. Both include Python and are unsigned. [SHA-256 checksums](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/SHA256SUMS.txt).

Open **Revisar propuestas** on the same computer. Select your project and a pending item, then confirm approval or rejection. Cancel leaves it pending. Only approved records appear in the published list.

Describe an existing project, the data you want and what your application should do with it. Confirm the proposed fields once. The plugin saves local settings and accepts proposals for review. This alpha is single-user. Scheduling, editing an existing Artifact, and cloud connections are separate work. The local CLI plugin includes the Skill. The experimental desktop extension exposes the same guidance through MCP. The server was exercised on Linux, including Codex tool discovery. Native desktop installation on Windows and macOS remains unconfirmed.
