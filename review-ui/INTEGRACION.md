# Integración en GitHub · review-ui 0.1.0

Entrega de Claude para la etapa 3 del [plan de producto](../docs/DISTRIBUTION.md): revisión gráfica local según el contrato de [PROJECTS.md](../docs/PROJECTS.md). Base: commit `3b8dee0`.

## Pasos

1. Copiá la carpeta `review-ui/` completa en la raíz del repositorio.
2. Mové `review-ui/packaging/github-workflow.yml` a `.github/workflows/review-ui.yml`.
3. Subí los cambios. GitHub Actions corre las pruebas y arma la app en Windows, macOS y Linux. Los instaladores quedan como artefactos del workflow: `RevisarPropuestas-0.1.0-Windows.exe` y `RevisarPropuestas-0.1.0-macOS.dmg`, más `SHA256SUMS.txt`.
4. Para publicar, creá la etiqueta `review-ui-v0.1.0`. El workflow arma un **borrador** de Release con los dos instaladores y las sumas SHA-256. Revisalo y publicalo a mano.
5. Cuando el Release esté publicado, enlazá los instaladores desde `docs/PROJECTS.md` y `docs/START.md`. Reemplazá «Hasta que esté disponible la revisión gráfica…» por el acceso directo **Revisar propuestas**. El README raíz no se tocó; actualizarlo queda a criterio de César.

## Qué no se modificó

El MCP (`projects/server.py`, `src/dot_artifact_bridge/projects.py`), la Skill, los paquetes de `downloads/` y el README raíz quedaron como estaban. La app solo los lee. `build.py` copia el backend sin cambios y `tests/test_packaging.py` comprueba que la copia sea idéntica.

## Dependencias del contrato

La ventana usa `open_projects()`, `Projects(directorio)`, `projects()`, `get()`, `pending()`, `approved(after)` y `review(project_id, record_id, "approve"|"reject")`. Si cambia alguna firma o el formato de `pending`/`approved` (`id`, `values`, `created`, `publication_seq`), hay que ajustar `revisar_propuestas/backend.py`. `tests/test_backend.py` y `tests/test_integration.py` lo detectan.

## Pruebas hechas (Linux, Python 3.12.13, Tk 9.0)

- 32 pruebas en verde: formato, traducciones, backend, ventana real con Xvfb, empaquetado y una prueba de punta a punta. En esa prueba el paquete publicado `bridge-projects.mcpb` crea un proyecto y una propuesta por MCP, la ventana la aprueba y `list_approved` la devuelve con secuencia 1.
- El ejecutable armado con PyInstaller pasó `--selftest`: cargó el backend copiado, aprobó una propuesta ficticia, canceló otra y cambió de idioma.
- La suite del repositorio sigue en verde.

## Pendiente

- **Primer armado en Windows y macOS.** Corre en GitHub Actions; no se pudo ejecutar en este entorno. Si falla, el registro del workflow indica el paso.
- **Firma digital.** Sin certificado de firma de código para Windows ni Developer ID con notarización para macOS, el sistema muestra una advertencia al instalar. El README de `review-ui` explica cómo seguir. Firmar requiere cuentas pagas de César.
- **Mac con procesador Intel.** `macos-latest` arma para Apple Silicon. Para Intel hace falta otro runner o un Python universal2.
