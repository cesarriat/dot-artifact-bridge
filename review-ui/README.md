# Revisar propuestas · Review proposals

[English](#english)

Ventana nativa para aprobar o rechazar lo que tu asistente propone en **Bridge Projects**. Funciona en tu computadora, sin navegador, sin internet y sin comandos.

![Propuestas pendientes](assets/screenshots/pendientes-es.png)

## Español

### Instalar

| Sistema | Qué hacer |
|---|---|
| Windows 10/11 | Descargá `RevisarPropuestas-…-Windows.exe` y hacé doble clic. Se instala para tu usuario, sin permisos de administrador, y crea el acceso directo **Revisar propuestas** en el escritorio y en el menú Inicio. |
| macOS 11 o posterior (Apple Silicon) | Abrí `RevisarPropuestas-…-macOS.dmg` y arrastrá **Revisar propuestas** a Aplicaciones. |

Mientras el instalador no tenga firma digital, el sistema puede advertir que el programa es desconocido. En Windows: **Más información → Ejecutar de todas formas**. En Mac: clic derecho sobre la app → **Abrir**, o **Configuración del Sistema → Privacidad y seguridad → Abrir igualmente**.

### Usar

1. Abrí **Revisar propuestas**.
2. A la izquierda elegí el proyecto. El número indica cuántas propuestas esperan.
3. En **Pendientes** tocá una propuesta: a la derecha aparecen todos sus valores.
4. **Aprobar** publica la propuesta. **Rechazar** la deja en el historial sin publicarla. Las dos piden confirmación. **Cancelar** no cambia nada.
5. **Publicadas** muestra solo las aprobadas, de la más nueva a la más vieja.
6. En el código actual, **Historial** reúne aprobaciones y rechazos de solo lectura. Los contadores incluyen todo el proyecto. La app receptora confirma la importación por separado.

El idioma se cambia arriba (ES / EN) y queda guardado. La lista se actualiza sola cada 15 segundos y al volver a la ventana. También con **Actualizar** o F5.

### Qué hace y qué no

- Lee y escribe solo la base local de Bridge Projects mediante `open_projects()` y `Projects`. No abre puertos ni se conecta a internet.
- Los valores se muestran como texto literal: no se abren enlaces ni se interpreta HTML. Los caracteres invisibles aparecen como `\uXXXX`.
- Solo una persona decide, con un clic y una confirmación. El asistente no puede aprobar: el MCP no tiene esa herramienta. La separación no impide que otro programa con tus permisos modifique archivos.
- Si otra ventana revisó la misma propuesta, se actualiza la lista y no se repite la decisión.
- Esta revisión no genera eventos v0.7.
- Datos: `%LOCALAPPDATA%\DotArtifactBridge\projects-v1` en Windows y `~/DotArtifactBridge/projects-v1` en Mac. Desinstalar la app no los borra. La preferencia de idioma queda en `review-ui.json`, en la carpeta `DotArtifactBridge`.

### Para desarrollo

Requiere Python 3.12 con Tk, desde una copia del repositorio.

```sh
cd review-ui
python -m revisar_propuestas --demo-budget --lang es  # base temporal con tres estados
python -m revisar_propuestas --demo           # datos ficticios temporales
python -m pytest -q tests                     # en Linux sin escritorio: xvfb-run -a python -m pytest -q tests
python packaging/build.py                     # app + instalador del sistema actual (PyInstaller 6.22.3; Windows: Inno Setup 6)
```

| Archivo | Función |
|---|---|
| `revisar_propuestas/app.py` | Ventana (Tkinter/ttk), diálogo de confirmación y panel de valores |
| `revisar_propuestas/backend.py` | Carga `projects/server.py` sin iniciar el MCP y usa `open_projects()`; traduce errores |
| `revisar_propuestas/formatting.py` | Texto literal, números exactos con separadores, fechas y resúmenes |
| `revisar_propuestas/i18n.py` | Textos ES/EN y detección del idioma del sistema |
| `packaging/build.py` | Copia sin cambios el backend real, arma con PyInstaller, prueba con `--selftest` y crea el instalador |
| `packaging/windows/installer.iss` | Instalador por usuario con los accesos directos |
| `../.github/workflows/review-ui.yml` | Armado automático en Windows, macOS y Linux |
| `tests/` | Formato, backend, ventana, empaquetado y prueba de punta a punta con `downloads/bridge-projects.mcpb` |

El código de Bridge Projects no se duplica: en el repositorio se importa desde `projects/`, `src/` y `scripts/`. En la app armada, `build.py` copia esos archivos sin cambios y una prueba verifica que coincidan byte a byte.

## English

A native window to approve or reject what your assistant proposes in **Bridge Projects**. It runs on your computer, with no browser, no internet and no commands.

- **Install.** Windows: run `RevisarPropuestas-…-Windows.exe`. It installs per user without admin rights and creates the **Revisar propuestas** shortcut on the desktop and Start menu. macOS (Apple Silicon): open the `.dmg` and drag the app to Applications. Until the installers are signed, use **More info → Run anyway** on Windows, or right-click → **Open** on a Mac.
- **Use.** Pick a project, select a pending proposal to see every value, then **Approve** or **Reject** (both ask for confirmation) or **Cancel** (no change). **Published** lists approvals, newest first. The current source adds read-only **History** with both approvals and rejections. Switch ES/EN in the header.
- **Scope.** It uses only `open_projects()` and `Projects` on the local store. Values are shown as literal text. Only a person can decide; the MCP has no approval tool. A conflicting decision refreshes the list without retrying. Local review emits no v0.7 events. Uninstalling keeps your data.
- **Development.** `python -m revisar_propuestas --demo-budget --lang en` opens a disposable three-state budget demo. Run `python -m revisar_propuestas --demo`, `python -m pytest -q tests` and `python packaging/build.py` from this folder with Python 3.12 and Tk.
