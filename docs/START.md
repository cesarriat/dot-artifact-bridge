# Dot Artifact Bridge · Empezá acá / Start here

[English](#english) · [Proyecto propio / My project](PROJECTS.md)

Esta página corresponde al ejemplo de inglés.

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

- **Claude Desktop** · [Download the experimental extension](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/dot-artifact-bridge.mcpb). Keep it intact. Open Settings → Desktop app → Extensions → Manage → Advanced settings → Install Extension. Select the file and review permissions. Requires MCPB 0.4 with uv support. The host may fetch Python and dependencies. Ask “Show my approved local English exercises without submitting anything.”
- **Claude Code or Codex** · [Bridge Local](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-local.zip) registers the plugin, Skill and server together. [Installation details](INSTALL.md).
- **Already connected** · [Download the standalone Skill](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-onboarding.zip) for compatible clients.

Both local packages use the default Bridge Local data directory. The desktop bundle serves the onboarding guide as an MCP prompt. A new synthetic database starts empty. Proposals require separate local human review. Neither package connects cloud clients automatically. The server entry point was exercised on Linux. Installation in Claude Desktop on Windows and macOS remains unconfirmed.
