# Dot Artifact Bridge · Empezá acá / Start here

[Empezá desde cualquier chat / Start from any chat](../START-HERE.md)

[English](#english) · [Proyecto propio / My project](PROJECTS.md)

## Si ya tenés un proyecto propio

### Windows de 64 bits · Instalación local recomendada

[Descargar Bridge Projects 0.1.5 para Windows](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.5/BridgeProjects-0.1.5-Windows.exe) · [SHA-256](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.5/SHA256SUMS.txt)

1. Abrí el instalador. Incluye el servidor MCP, la Skill, Python y **Revisar propuestas**. La descarga es pública. Windows puede mostrar una advertencia porque el archivo carece de firma digital.
2. Si usás Claude Desktop, tocá **Conectar Claude Desktop** una vez. Si está abierto, salí desde el ícono junto al reloj y dejá Bridge abierto. Cuando indique que está configurado, reabrí Claude y preguntá «¿Cómo está Bridge?».
3. Describí el proyecto en tu asistente local. Para aprobar o rechazar, abrí **Revisar propuestas** desde el escritorio.

Si ya tenés el proyecto, pedí que lo busque. Una conexión local no habilita automáticamente un Dot de ChatGPT ni un Artifact de Claude.

### Alternativas y componentes por separado

Si usás Mac o ya instalaste el servidor por separado, consultá la [guía de Bridge Projects](PROJECTS.md). Descargá la ventana por separado solo si te falta.

**Revisar propuestas 0.1.0** · [Windows](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/RevisarPropuestas-0.1.0-Windows.exe) · [macOS · Apple Silicon](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/RevisarPropuestas-0.1.0-macOS.dmg)

Descarga directa sin cuenta de GitHub. Abrí el `.exe` en Windows o el `.dmg` en Mac. Ambos incluyen Python y carecen de firma digital. [Sumas SHA-256](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/SHA256SUMS.txt).

La ventana trabaja con Bridge Projects. El ejemplo de inglés de abajo usa otra base local.

## Español

### Uso Claude Desktop y quiero evitar la terminal

1. [Descargá la extensión local](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/dot-artifact-bridge.mcpb). Conservá el archivo completo, sin descomprimir.
2. En Claude Desktop, abrí **Configuración → Aplicación de escritorio → Extensiones → Administrar**. Si aparece **Extensiones** directamente, entrá ahí. En **Configuración avanzada → Instalar extensión** elegí el archivo descargado. Revisá el origen y los permisos antes de aceptar.
3. En un chat de escritorio, podés pedirle lo siguiente.

> Usá Dot Artifact Bridge para mostrarme los ejercicios de inglés aprobados en esta computadora. Si todavía no hay ninguno, explicame qué puedo hacer con el ejemplo local. No envíes propuestas.

La extensión experimental requiere un cliente compatible con MCPB 0.4 y el entorno uv. El cliente puede descargar Python y las dependencias. Si no ofrece esa opción o tu empresa bloquea extensiones, conservá las políticas del equipo. [Instrucciones oficiales de Claude](https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop).

### Uso Claude Code o Codex

[Descargá Bridge Local](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-local.zip). Extraé el ZIP y abrí **setup-windows.cmd**. Elegí tu cliente. Requiere Python 3.12+ y el cliente instalado. El plugin registra el MCP y la Skill juntos. [Otros sistemas y detalles](INSTALL.md).

### Ya tengo un MCP conectado

[Descargá solo la Skill](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-onboarding.zip) si tu cliente admite importar Skills. El plugin de orientación del catálogo de GitHub contiene las mismas instrucciones.

### Qué queda en tu equipo

Las dos instalaciones locales usan la misma carpeta predeterminada de Bridge Local bajo tu perfil. Solo admiten ejemplos ficticios. El servidor permite consultar sus capacidades, listar publicaciones, leer una publicación y proponer un ejercicio o un resultado ficticio. Una base nueva empieza vacía. Las propuestas quedan pendientes de [revisión local del operador](INSTALL.md). La extensión no trae una interfaz de aprobación.

La extensión ofrece la guía como prompt MCP si el cliente lo admite. La instalación de una Skill independiente es opcional. Ningún paquete inicia túneles ni pide claves. Para un Dot o un Artifact alojado hace falta conectar y autorizar cada servicio por separado. [Cómo funcionó el piloto](PUBLICATION-PILOT.md).

## English

### Windows 64-bit · Recommended local setup

[Download Bridge Projects 0.1.5 for Windows](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.5/BridgeProjects-0.1.5-Windows.exe) · [SHA-256](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.5/SHA256SUMS.txt)

This unsigned installer includes Python, the MCP server, the Skill and **Revisar propuestas**. For Claude Desktop, choose **Connect Claude Desktop** once. Quit Claude from the tray if open, leave Bridge open and reopen Claude once configured. Ask “How is Bridge?”. Use the review shortcut to approve or reject proposals. Cloud Dots and Artifacts need separate connectors.

### Separate packages

### Your own project

Start with [Bridge Projects](PROJECTS.md). If it is already connected, install the review app on the same computer and select your project. The English demo below uses a separate database.

**Revisar propuestas 0.1.0** · [Windows](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/RevisarPropuestas-0.1.0-Windows.exe) · [macOS · Apple Silicon](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/RevisarPropuestas-0.1.0-macOS.dmg)

Download directly without a GitHub account. Open the Windows `.exe` or Mac `.dmg`. Both include Python and are unsigned. [SHA-256 checksums](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/SHA256SUMS.txt).

### English demo

- **Claude Desktop** · [Download the experimental extension](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/dot-artifact-bridge.mcpb). Keep it intact. Open Settings → Desktop app → Extensions → Manage → Advanced settings → Install Extension. Select the file and review permissions. Requires MCPB 0.4 with uv support. The host may fetch Python and dependencies. Ask “Show my approved local English exercises without submitting anything.”
- **Claude Code or Codex** · [Bridge Local](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-local.zip) registers the plugin, Skill and server together. [Installation details](INSTALL.md).
- **Already connected** · [Download the standalone Skill](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-onboarding.zip) for compatible clients.

Both local packages use the default Bridge Local data directory. The desktop bundle serves the onboarding guide as an MCP prompt. A new synthetic database starts empty. Proposals require separate local human review. Neither package connects cloud clients automatically. The server entry point was exercised on Linux. Installation in Claude Desktop on Windows and macOS remains unconfirmed.
