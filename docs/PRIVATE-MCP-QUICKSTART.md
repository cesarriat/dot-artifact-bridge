# Private MCP pilot / Piloto MCP privado

**Status (2026-12-10):** the private diagnostic plugin returned an exact echo
through OpenAI Secure MCP Tunnel from a ChatGPT Plus conversation. A separate
Dot invocation, replacement of the diagnostic server, Claude integration and
event subscription still require live verification.

This adapter uses the existing Bridge SQLite protocol, not a mock echo. It
exists solely to test the connection with harmless fixed synthetic data. It
does not expose the local REST service, arbitrary commands, real learning
results, legal records, credentials, or any approval tool over MCP.

## Run locally

Install from the v0.5 branch into a dedicated Python 3.12+ virtual environment:

    python -m pip install -e .
    python -m dot_artifact_bridge.pilot_mcp --directory ./synthetic-pilot serve

Use an absolute path to the virtual environment Python and a fresh dedicated
data directory when setting the tunnel client's supervised stdio invocation.
Reuse the existing private tunnel and restricted runtime key; do not run two
clients under the same tunnel ID. In the client's existing working profile,
replace its embedded diagnostic server with the equivalent of:

    --mcp-command "python -m dot_artifact_bridge.pilot_mcp --directory ./synthetic-pilot serve"

Check the installed tunnel-client's help for the exact supported syntax and
Windows quoting. Preserve the existing secret storage and workspace scope.
Keep the database and logs private. Stop the diagnostic client before starting
the replacement; restore the diagnostic profile if startup fails.
Refresh the plugin tool list and confirm that the only visible tools are
server_info, propose_demo_pack, list_demo_publications, get_demo_record,
submit_demo_feedback. These tools have no local-operator approval capability.

The private tunnel authorizes the ChatGPT connection, not arbitrary clients.
Do not serve this fixture via public HTTP or connect another workspace.
This is not production authentication or an event-capable MCP server.

## Acceptance test

1. ChatGPT or the Dot calls `server_info` and obtains version 0.5-pilot.
2. Generate a fresh 16-hex-digit challenge prefixed with BRIDGE- and use
   `propose_demo_pack`. Expect pending and a stable full record ID.
3. Confirm pending cannot be read using `get_demo_record` or used as feedback.
4. The local human examines and reviews the exact record:
   ```sh
   python -m dot_artifact_bridge.pilot_mcp --directory ./synthetic-pilot pending
   python -m dot_artifact_bridge.pilot_mcp --directory ./synthetic-pilot review RECORD_ID approve
   ```
   Type YES only after review. A repeat submission must not create another record.
5. Read the approved record using the MCP tool and verify challenge, ID and publication sequence.
6. Submit fixed fictional feedback using `submit_demo_feedback`, review locally
   and read it. Do not enter real practice results.
7. Claude must have its own authorized connection before cross-vendor validation.
   Do not claim the private OpenAI tunnel grants Claude access.

## Test status

The two tests in tests/test_pilot_mcp.py passed in a local Python 3.12 MCP SDK
1.29.0 process, invoked directly because pytest was unavailable in that runtime.
The tests use a real stdio MCP client/server handshake, pending/approved state,
deduplication, synthetic feedback, and isolation of non-pilot data. The adapter
has not yet been deployed on a Windows host.

## Español

Este piloto usa SQLite y datos fijos ficticios. El MCP puede proponer y leer
registros aprobados; solo un operador local puede aprobar. Primero se prueba
desde ChatGPT y Dot. Claude necesita su propio acceso autorizado. Los eventos
son una etapa distinta, descrita en [MCP-EVENTS-PILOT.md](MCP-EVENTS-PILOT.md).
