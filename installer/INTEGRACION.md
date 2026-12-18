# Integración en GitHub · installer 0.1.0

Entrega de Claude para el punto 4 del [plan](../docs/DISTRIBUTION.md): instalador unificado local para Windows. Base: commit `9218ca0`.

## Pasos

1. Copiá la carpeta `installer/` completa en la raíz del repositorio.
2. Mové `installer/packaging/github-workflow.yml` a `.github/workflows/installer.yml`.
3. Subí los cambios. El workflow corre las pruebas en Linux y Windows y arma el instalador en Windows. El artefacto `bridge-projects-windows` trae `BridgeProjects-0.1.0-Windows.exe` y `SHA256SUMS.txt`.
4. Para publicar, creá la etiqueta `bridge-projects-v0.1.0`. El workflow arma un **borrador** de Release. Revisalo y publicalo a mano.
5. Con el Release publicado, en `START-HERE.md`, `docs/START.md` y `docs/PROJECTS.md` agregá la descarga única para Windows como primera opción. Las rutas anteriores (extensión `.mcpb`, plugin con Python y Revisar propuestas por separado) pueden quedar como alternativas o para Mac. El README raíz es parte del punto 6.

## Qué reutiliza y qué no se modificó

- **Servidor:** `projects/server.py`, `src/dot_artifact_bridge/projects.py` y `scripts/windows_home.py`, sin cambios. `bridge-projects-mcp.exe` llama a `open_projects()` y `make_server()` tal cual.
- **Guía:** `projects/skills/bridge-projects/SKILL.md` (la de `9218ca0`) va como instrucciones del servidor, en las carpetas de Skills de Claude Code y Codex, y como ZIP (`downloads/bridge-projects-skill.zip`) para subir en Claude web.
- **Revisar propuestas:** la app de `review-ui/` entra en el mismo paquete. También se reutilizan su estilo, su detección de idioma y su preferencia guardada.
- `build.py` toma la lista de archivos de `review-ui/packaging/build.py` y agrega la Skill. `tests/test_server_and_packaging.py` verifica que las copias sean idénticas.
- No se modificaron el MCP, la Skill, `review-ui/`, `downloads/` ni los README.

## Pruebas hechas (Linux, Python 3.12.13, Tk 9.0, mcp 1.29.0)

- 32 pruebas de `installer/tests` en verde. Usan una computadora Windows simulada con Claude Desktop de Microsoft Store, un Claude Code falso, Codex, ChatGPT Desktop y las instalaciones anteriores. Cubren: conectar y desconectar sin tocar lo ajeno, respaldos, archivos ilegibles, Claude Desktop abierto, conflictos, rutas con comillas, actualización de rutas viejas, limpieza al desinstalar sin cambiar la base de proyectos, la ventana real y el servidor por stdio.
- Las 32 pruebas de `review-ui/tests` siguen en verde.
- El paquete armado con PyInstaller pasó sus dos `--selftest`. En el de Bridge Projects, la app conecta una computadora simulada, inicia el `bridge-projects-mcp` armado, recibe sus 5 herramientas y limpia al final. Un cliente MCP aparte creó un proyecto y una propuesta con ese ejecutable, y `BridgeProjects --status` contó 1 proyecto y 1 pendiente.

## Pendiente

- **Primer armado e instalación en Windows.** Corre en GitHub Actions. No se pudo compilar Inno Setup ni ejecutar el `.exe` en este entorno.
- **Firma digital.** Sin certificado de firma de código, Windows muestra una advertencia al instalar.
- **Claude Desktop.** Lee su configuración al iniciar; por eso hay que cerrarlo antes de conectar y volver a abrirlo después. Hay reportes de que una actualización de Claude Desktop puede reescribir ese archivo. En ese caso Bridge Projects muestra «Lista para conectar» y se vuelve a conectar con un clic.
- **Mac:** fuera de esta etapa.
- **Punto 5 (Dot y Artifacts en la nube):** no implementado, a propósito.
