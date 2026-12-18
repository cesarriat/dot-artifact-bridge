# Bridge Projects para Windows · instalador único

[English](#english)

Un solo archivo instala todo lo local: el servidor MCP de Bridge Projects, su guía (Skill) y **Revisar propuestas**. No hace falta Python, terminal ni claves.

![Estado y conexiones](assets/centro-es.png)

## Español

### Instalar

1. Descargá `BridgeProjects-…-Windows.exe` y hacé doble clic. Se instala para tu usuario, sin permisos de administrador.
2. Al terminar se abre **Bridge Projects**. Muestra qué apps de IA encontró en esta computadora.
3. Tocá **Conectar todas las apps listas**, o **Conectar** en cada una. Si Claude Desktop está abierto, te pide cerrarlo primero.
4. Cerrá y volvé a abrir cada app conectada. Desde ese momento podés pedirle a tu asistente que cree un proyecto.
5. Para decidir sobre las propuestas, abrí **Revisar propuestas** desde el escritorio o desde Bridge Projects.

Mientras el instalador no tenga firma digital, Windows puede mostrar «Windows protegió tu PC». Tocá **Más información → Ejecutar de todas formas**.

### Qué apps detecta y qué cambia

| App | Cómo la detecta | Qué cambia al conectar |
|---|---|---|
| Claude Desktop | Instalación de Microsoft Store (MSIX) o clásica | Agrega `bridge-projects` a `claude_desktop_config.json`. En la versión de Microsoft Store usa la copia que la app realmente lee, dentro de `Packages\Claude_…\LocalCache\Roaming\Claude`. Conserva todo lo demás y guarda un respaldo. |
| Claude Code | Comando `claude` que responde «Claude Code» | `claude mcp add --scope user bridge-projects` y la guía en `~/.claude/skills/bridge-projects`. |
| Codex | Comando `codex`, la carpeta `~/.codex` o la app de escritorio | Un bloque marcado en `~/.codex/config.toml` y la guía en `~/.agents/skills/bridge-projects`. |
| ChatGPT Desktop | App de Microsoft Store | Usa la misma configuración que Codex. Solo aparece en las conversaciones que corren en la computadora. |

Cada conexión lleva una marca. Así se distingue de lo que no creó este instalador y nunca se toca nada ajeno. Si ya existe otra conexión con el mismo nombre, se conserva y se avisa.

### Lo que esta instalación no hace

- Un **Dot de ChatGPT**, **claude.ai en el navegador** y los **Artifacts** trabajan en la nube y no ven este servidor local, aunque una app figure «Conectada». Conectarlos es el paso 5 del plan; todavía no está disponible.
- No abre puertos ni túneles, no se conecta a internet y nunca pide claves.
- No aprueba nada: solo una persona decide, en Revisar propuestas.

### Instalaciones anteriores

Se detectan y se conservan:

- el plugin que usa Python (`projects-runtime`): si ya conectó Claude Code o Codex, no se duplica;
- la extensión de Claude Desktop (`.mcpb`): no se agrega otra conexión;
- Revisar propuestas instalada por separado: se conservan sus accesos directos;
- la instalación de prueba con datos ficticios (`local-02`).

Si una app guardó proyectos dentro de su carpeta virtual de Microsoft Store, Bridge Projects lo avisa.

### Actualizar y desinstalar

- **Actualizar:** ejecutá un instalador más nuevo. Se reemplaza el programa; los proyectos, las propuestas y las conexiones se conservan.
- **Desinstalar:** desde Configuración de Windows → Aplicaciones. Quita solo las conexiones y guías que creó este instalador. Los proyectos quedan en `%LOCALAPPDATA%\DotArtifactBridge\projects-v1`.

### Para desarrollo

Requiere Python 3.12 con Tk y `mcp==1.29.0`, desde una copia del repositorio.

```sh
python installer/packaging/launch_center.py              # la ventana, sobre esta computadora
python -m pytest -q installer/tests                      # Linux sin escritorio: xvfb-run -a python -m pytest -q installer/tests
python installer/packaging/build.py                      # en Windows: carpeta + instalador (PyInstaller 6.22.3 e Inno Setup 6)
```

| Archivo | Función |
|---|---|
| `bridge_setup/clients.py` | Detectar, conectar y desconectar Claude Desktop, Claude Code, Codex y ChatGPT Desktop |
| `bridge_setup/configs.py` | Cambios mínimos y reversibles en JSON, TOML y carpetas de Skills, con respaldo y validación |
| `bridge_setup/inventory.py` | Proyectos (solo lectura), instalaciones anteriores y prueba del servidor por stdio |
| `bridge_setup/center.py` | Estado completo, conectar todo lo listo y limpieza al desinstalar |
| `bridge_setup/ui.py` | Ventana bilingüe con el estilo de Revisar propuestas |
| `bridge_setup/mcp_entry.py` | `bridge-projects-mcp.exe`: ejecuta `projects/server.py` sin cambios |
| `packaging/build.py` | Copia los originales, arma los tres programas, los prueba y crea el instalador |
| `packaging/windows/BridgeProjects.iss` | Instalador por usuario, accesos directos, actualización y desinstalación |
| `tests/` | Computadora Windows simulada, Claude Code falso, ventana real, servidor por stdio y empaquetado |

Nada del servidor, la Skill ni Revisar propuestas se copia en `installer/`: el armado toma los archivos del repositorio y una prueba verifica que sean idénticos.

## English

One Windows installer for everything local: the Bridge Projects MCP server, its guide (Skill) and **Revisar propuestas**. No Python, terminal or keys.

- **Install.** Run `BridgeProjects-…-Windows.exe`. It installs per user without admin rights, then opens **Bridge Projects**, which lists the AI apps found on this computer. Select **Connect all ready apps** or connect each one, then restart those apps. Until the installer is signed, use **More info → Run anyway**.
- **Detected apps.** Claude Desktop (Microsoft Store or classic, including the virtualized config path), Claude Code (`claude mcp add --scope user` plus a personal Skill), Codex (a marked block in `~/.codex/config.toml` plus a Skill in `~/.agents/skills`) and ChatGPT Desktop (shares Codex settings, local conversations only). Every change is marked, backed up and reversible. Foreign entries are never modified.
- **Scope.** A ChatGPT Dot, claude.ai in a browser and Artifacts run in the cloud and cannot reach this local server. That is step 5 of the roadmap. No ports, tunnels, internet access or keys.
- **Previous installs.** The Python plugin, the Claude Desktop extension, a standalone Revisar propuestas and the synthetic `local-02` runtime are detected and kept. No duplicate connections are added.
- **Update and uninstall.** Newer installers replace the program and keep projects and connections. Uninstalling removes only what this installer created. Projects stay in `%LOCALAPPDATA%\DotArtifactBridge\projects-v1`.
