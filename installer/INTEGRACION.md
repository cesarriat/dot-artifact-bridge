# Integración en GitHub · installer 0.1.0

Entrega de Claude para el punto 4 del [plan](../docs/DISTRIBUTION.md): instalador unificado local para Windows. Base: commit `9218ca0`.

## Integración completada · 18 de diciembre de 2026

- [Workflow](../.github/workflows/installer.yml) y [ejecución de la versión 0.1.0](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50214390895). Windows y Linux pasaron 33 pruebas cada uno tras corregir la copia de la guía con saltos de línea CRLF.
- En Windows se instaló el ejecutable en una carpeta temporal, se ejecutó la prueba interna con cinco herramientas y se desinstaló. Los clientes de IA se simularon. La prueba no incluye cuentas ni permisos de servicios externos.
- [Descargas públicas](https://github.com/cesarriat/dot-artifact-bridge/releases/tag/bridge-projects-v0.1.0), [verificación de descarga sin sesión](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50214755974) y [guía](../START-HERE.md). Para futuras versiones, las etiquetas `bridge-projects-vX.Y.Z` generan borradores.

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

- **Clientes reales.** La instalación en el entorno temporal de Windows no acredita acceso en una sesión con cuenta real.
- **Firma digital.** Sin certificado de firma de código, Windows muestra una advertencia al instalar.
- **Claude Desktop.** Lee su configuración al iniciar; por eso hay que cerrarlo antes de conectar y volver a abrirlo después. Hay reportes de que una actualización de Claude Desktop puede reescribir ese archivo. En ese caso Bridge Projects muestra «Lista para conectar» y se vuelve a conectar con un clic.
- **Mac:** fuera de esta etapa.
- **Punto 5 (Dot y Artifacts en la nube):** no implementado, a propósito.
