# Bridge 0.2.0 · Instalación / Installation

[Español](#español) · [English](#english) · [MIT](../LICENSE)

## Español

**Desde cero** · [Descargá Bridge Local](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-local.zip), extraé toda la carpeta y abrí `setup-windows.cmd` en Windows. Elegí Codex CLI, Claude Code o solo preparar. Necesitás Python 3.12 o superior, acceso a los paquetes de Python y el cliente de línea de comandos elegido. No requiere cuenta de administrador, claves ni puertos públicos.

**Con asistente local** · En vez de descargar a mano, podés pedirle lo siguiente.

> Revisá https://github.com/cesarriat/dot-artifact-bridge y docs/INSTALL.md. Si ya tengo un Bridge operativo, conservalo y decime qué acceso tiene este cliente. Si necesito un entorno local nuevo, instalá Bridge Local para este cliente. Verificá el plugin en modo lectura. No abras túneles, no escribas propuestas ni apruebes registros.

**Si ya contás con un servidor**, usá la [Skill](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-onboarding.zip) o el [plugin de orientación](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-onboarding-plugin.zip). Ambos incluyen el mismo procedimiento. Contienen instrucciones y no ejecutan instalaciones por sí mismos.

La instalación local crea un entorno virtual, una base SQLite de pruebas y un catálogo privado con rutas de este equipo. La comprobación inicia el proceso MCP por entrada y salida estándar, descubre cinco herramientas y consulta `server_info`. Al terminar, ese proceso se cierra. El cliente inicia otro al usar el complemento. Un resultado local correcto no acredita que el Dot o el Artifact en la nube tengan acceso.

## English

**Starting fresh** · [Download Bridge Local](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-local.zip), extract the complete folder and open `setup-windows.cmd` on Windows, or run one command below. Use Python 3.12+, access to Python packages and your selected CLI. The local server requires no admin rights, API key or public port.

> Inspect https://github.com/cesarriat/dot-artifact-bridge and docs/INSTALL.md. Preserve existing working connections. If a fresh local setup is needed, install Bridge Local for this client and verify plugin access in read-only mode. Do not open tunnels, propose or approve records.

**Already connected** · Choose the [Skill](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-onboarding.zip) or [guidance plugin](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-onboarding-plugin.zip). They provide the same instructions. The separate local installer creates a virtual environment, synthetic SQLite store and local catalog. The probe starts a temporary stdio server, checks five tools and reads server_info. The host starts its own process on demand.

## Comandos / Commands

Desde la raíz del ZIP extraído o del repositorio, elegí un comando. From the extracted root or checkout, choose one command. Windows · Usá una cuenta estándar, sin elevar permisos. Run as a standard user. The launcher checks `py -3.12`, `py -3`, then `python` for Python 3.12+.

```sh
python -I scripts/setup_bridge.py --client codex
python -I scripts/setup_bridge.py --client claude
python -I scripts/setup_bridge.py --client prepare
```

- **Codex** · `codex plugin list` → `bridge-local@cesarriat-local`. Check for the five MCP tools in the actual client.
- **Claude Code** · `claude plugin list`. Reopen the client if needed and inspect `/mcp`. Claude Code and an Artifact in claude.ai have separate permissions.
- **Prepare** · Generates the private plugin and checks the server without registering a client. Repeat the command with the selected client when ready.
- **Ubicación / Location** · Windows `%LOCALAPPDATA%\DotArtifactBridge\local-02`, other systems `~/DotArtifactBridge/local-02`. Override with `--home` pointing to a fresh private directory. Use the same path on retry. For an offline wheelhouse use `--wheels PATH`.
- **Errores / Errors** · If the CLI is missing, install the intended client and rerun. If a package download fails, check network access or the wheelhouse. If a catalog name is occupied, inspect it first. Never delete another installation. The installer records registration steps locally. After removing a plugin manually, reinstall it from the existing local catalog with `codex plugin add bridge-local@cesarriat-local` or `claude plugin install bridge-local@cesarriat-local`.
- **Privacidad / Privacy** · Keep this directory private. Never upload the generated catalog, runtime, database or credentials. Check Windows folder permissions before connecting external accounts. Use synthetic data only. To remove the integration, uninstall the plugin and remove its local catalog in each client. Retain the private folder until you decide what to do with the data.

## Dot y Artifact / Cloud clients

**Paso independiente.** El instalador deja desactivadas las conexiones externas. Si ya existe un piloto privado, seguí con su directorio y su guía originales. Nunca mezcles bases de instalaciones distintas. En una instalación nueva, el operador puede iniciar los adaptadores desde el directorio local con los comandos de abajo. La suscripción, el túnel privado de OpenAI y el conector autenticado de Claude requieren autorización por separado. No uses una clave administrativa.

**Separate step.** Local setup keeps external connections off. Keep previous pilots in their original directories. For a new installation only, the commands below target the same synthetic database. Follow [private pilot controls](https://github.com/cesarriat/dot-artifact-bridge/blob/main/docs/PUBLICATION-PILOT.md) with these commands in place of the legacy wrapper. Use a restricted tunnel credential, verified callback allowlist and a separate authenticated Claude endpoint. Do not publish the loopback services directly.

From the private installation directory, replace `runtime/bin/python` with `runtime\Scripts\python.exe` on Windows. Run each server separately only after authorization. Keep credentials out of chat.

```sh
runtime/bin/python -I bridge.py check
runtime/bin/python -I bridge.py status
runtime/bin/python -I bridge.py events
runtime/bin/python -I bridge.py consumer
```

Local stdio uses the fixed v0.5 synthetic tools. The optional v0.7 event adapter listens on loopback 8767 and the authenticated consumer on loopback 8765. The local operator can use `pending`, `approve PACK_ID` and `approve-notify SUMMARY_ID` as actions of the same bridge.py. Human confirmation is required. Never approve through an agent.

## Catálogos de orientación / Guidance catalogs

For existing MCP connections, these optional catalogs supply only the onboarding instructions.

```sh
codex plugin marketplace add cesarriat/dot-artifact-bridge
codex plugin add bridge-onboarding@cesarriat-bridge
```

```sh
claude plugin marketplace add cesarriat/dot-artifact-bridge
claude plugin install bridge-onboarding@cesarriat-bridge
```

GitHub distribution only. [OpenAI package reference](https://developers.openai.com/plugins/build/plugins) · [Claude Code plugins](https://code.claude.com/docs/en/plugins-reference)

## Qué se probó / Test scope

| Package | Evidence | Open check |
|---|---|---|
| `bridge-onboarding@cesarriat-bridge` | Reported by the operator at `9f376cc` with Claude Code 2.1.346 in an isolated profile. Installed 0.1.0, one Skill, zero MCP servers. | No signed-in session or 0.2.0 validation in that report. |
| `bridge-local@cesarriat-local` | Separate installer, local stdio server and one Skill. Codex CLI discovered five tools on Linux. | Authenticated Claude session and Windows installation. |

**Claude Code 2.1.346 · f0c81aa** · El operador reportó que en Linux el plugin local se instaló con una Skill y un servidor MCP. El comando del servidor expuso cinco herramientas. Se verificaron la segunda ejecución y permisos 700/600. Esa prueba queda registrada. Cuando haya una sesión iniciada, revisá `/mcp` y consultá solo `server_info`. No hace falta reinstalar ni abrir túneles.

**Windows** · Setup creates a new directory directly with the Windows security API. It verifies the owner and protected ACL before writing installation files. No PowerShell execution policy change is required. If an existing directory fails validation, choose a new path. Keep previous data untouched.

[Setup plan](../deploy/setup-plan.json) · Execute only the authorized step. Null commands describe manual boundaries. The plan is not an unattended runner. Use **Dot Artifact Bridge** as the connector display name for a new private test. Keep existing connections unchanged.

The older `skills/dot-artifact-bridge` belongs to the earlier kit. Use `bridge-onboarding` for new installations. The legacy Windows command `scripts\\bridge-pilot.cmd test` runs the pilot subset with a 120-second deadline. Run `python -m pytest -q` in a development checkout for the complete suite.
