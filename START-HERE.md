# Bridge Projects · Empezá con tu proyecto

Pegá el enlace de esta guía en ChatGPT o Claude junto con una frase sobre tu aplicación. Podés empezar desde cualquiera de los dos. Para usar las herramientas locales necesitás un cliente compatible en tu computadora.

> Leé https://raw.githubusercontent.com/cesarriat/dot-artifact-bridge/main/START-HERE.md y guiame en español. Ya tengo una aplicación de presupuestos. Quiero comparar precios de materiales entre proveedores. Detectá qué tengo disponible y ayudame con el siguiente paso sin cambiar mi aplicación.

Cambiá el ejemplo por tu objetivo. Si tu chat no abre enlaces, adjuntá esta guía. Ninguna descarga requiere una cuenta de GitHub.

## Elegí solo lo que te falta

- **Ya usás Bridge Projects.** Pedile al asistente que busque tu proyecto por nombre. Si lo encuentra, seguí con ese proyecto.
- **Usás Claude Desktop.** [Descargá la extensión experimental](https://raw.githubusercontent.com/cesarriat/dot-artifact-bridge/main/downloads/bridge-projects.mcpb). Conservá el archivo entero. En Configuración → Extensiones → Configuración avanzada → Instalar extensión, elegí el archivo. Requiere compatibilidad con MCPB 0.4 y uv. Incluye las instrucciones y el servidor local.
- **Usás Claude Code o Codex CLI.** [Descargá el plugin](https://raw.githubusercontent.com/cesarriat/dot-artifact-bridge/main/downloads/bridge-projects.zip). Requiere Python 3.12 o superior. Extraé la carpeta y en Windows abrí `setup-windows.cmd`. En otros sistemas seguí la [guía de instalación](https://github.com/cesarriat/dot-artifact-bridge/blob/main/docs/PROJECTS.md).
- **Solo necesitás las instrucciones.** [Descargá la Skill](https://raw.githubusercontent.com/cesarriat/dot-artifact-bridge/main/downloads/bridge-projects-skill.zip) si tu cliente permite importarla. Por sí sola puede guiarte. Para guardar propuestas necesitás el servidor.
- **Estás en otro chat, un Dot o un Artifact.** Podés diseñar el proyecto acá. Para guardar datos, el asistente debe tener acceso a Bridge Projects en esa sesión. Instalar la extensión en otra aplicación no le da acceso a este chat.

## Tu primera propuesta

1. Describí qué querés comparar. Revisá los campos que sugiere el asistente y confirmá si querés guardar el proyecto local.
2. Pedile que proponga un dato de prueba. Por ejemplo, “Proponé cemento a 10 USD de Proveedor A el 17 de diciembre de 2026”. Usá datos ficticios o no sensibles.
3. En el mismo equipo y usuario, instalá **Revisar propuestas** para [Windows](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/RevisarPropuestas-0.1.0-Windows.exe) o [Mac con Apple Silicon](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/RevisarPropuestas-0.1.0-macOS.dmg). Es una aplicación aparte. Incluye Python. Los instaladores están sin firmar y el sistema puede advertírtelo. [Versión y sumas de control](https://github.com/cesarriat/dot-artifact-bridge/releases/tag/review-ui-v0.1.0).
4. Elegí el proyecto, abrí **Pendientes** y decidí. Solo vos aprobás. Después pedile al asistente que lea lo publicado. Esa lectura confirma la publicación local. La importación en tu aplicación requiere una integración adicional.

## Instrucciones para el asistente / Assistant instructions

Respond in the user's language. Read [the Bridge Projects guide](https://raw.githubusercontent.com/cesarriat/dot-artifact-bridge/main/projects/skills/bridge-projects/SKILL.md) if accessible. Use the capabilities visible in this session. When the project tools are available, start with a read-only project lookup for the requested project. Otherwise ask only for the missing client and operating system information, then offer the one applicable route above. If the user wants a cloud Dot and Artifact, explain the connector gap before offering local downloads. Never ask for secrets or make changes during discovery. Never claim a scheduled task, import or cloud connection from a local installation.

[Plan de distribución y conectores](https://github.com/cesarriat/dot-artifact-bridge/blob/main/docs/DISTRIBUTION.md)
