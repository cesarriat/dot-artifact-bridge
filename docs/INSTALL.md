# Bridge Onboarding 0.1.0

[Español](#español) · [English](#english) · [Skill](../distribution/skills/bridge-onboarding/SKILL.md) · [MIT](../LICENSE)

## Español

**Elegí una opción.** El plugin ya incluye la Skill. Las dos descargas contienen instrucciones y la licencia. El plugin agrega el manifiesto. No ejecutan un servidor ni incluyen claves.

| Tu entorno | Cómo empezar |
|---|---|
| Cliente con importación de Skills | [Descargá la Skill ZIP](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-onboarding.zip) e importala desde la opción de Skills si está disponible. |
| Cliente que admite plugins portables | [Descargá el plugin ZIP](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-onboarding-plugin.zip) o usá el catálogo de este repositorio. |
| Codex o Claude Code con acceso local | Pegá el pedido de abajo o usá los comandos de tu cliente. |

> Revisá https://github.com/cesarriat/dot-artifact-bridge y su archivo docs/INSTALL.md. Instalá solo el plugin bridge-onboarding desde el catálogo del repositorio si tu cliente lo permite. Comprobá que esté habilitado. Usá la Skill para verificar en modo lectura mi conector existente. Si falta acceso, indicame el paso exacto. No pidas claves ni escribas registros.

Un chat sin acceso local puede orientarte. Si ya tenés el conector, conservá su configuración. Si falta el servidor, el [piloto privado](PUBLICATION-PILOT.md) requiere preparación técnica y autorización por cliente. Nunca expongas el servicio local genérico. El usuario autoriza cada conexión en el proveedor correspondiente.

## English

Choose one route. [Download the Skill](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-onboarding.zip) for a client with Skill import, or [download the portable plugin](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-onboarding-plugin.zip) for compatible hosts. The plugin includes the same instructions. For an assistant with local access, send this request.

> Review https://github.com/cesarriat/dot-artifact-bridge and docs/INSTALL.md. Install only bridge-onboarding from the repository catalog if supported. Confirm it is enabled. Use the Skill to check my existing connector in read-only mode. Give me one missing step if needed. Never request secrets or write records.

The package carries no server or account credentials. Keep an existing authorized connector. If you need a server, the [private pilot](PUBLICATION-PILOT.md) requires technical setup and separate client authorization. Keep the generic local demo private.

## Codex CLI

```sh
codex plugin marketplace add cesarriat/dot-artifact-bridge
codex plugin add bridge-onboarding@cesarriat-bridge
codex plugin list
```

## Claude Code

```sh
claude plugin marketplace add cesarriat/dot-artifact-bridge
claude plugin install bridge-onboarding@cesarriat-bridge
```

## Alcance / Scope

- **Verificado** · Instalación desde una copia local del catálogo en Codex CLI. Pendiente de prueba en Claude Code y de instalación remota desde GitHub. Un plugin en Claude Code no habilita por sí mismo un Artifact en claude.ai.
- **Verified** · Local Codex CLI catalog installation. Claude Code and remote GitHub installation remain unverified. Installing in one client grants no other client access.
- **Distribución / Distribution** · GitHub only. No listing in the official OpenAI or Anthropic directories. No shared MCP endpoint.
- [OpenAI plugin packaging](https://developers.openai.com/plugins/build/plugins) · [Claude Code marketplaces](https://code.claude.com/docs/en/plugins/create-marketplace)
