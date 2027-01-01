"""Bridge Projects local entry point, isolated from the synthetic adapters."""
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from dot_artifact_bridge.projects import Projects


def open_projects():
    base = Path(os.environ["LOCALAPPDATA"]) if os.name == "nt" else Path.home()
    folder = base / "DotArtifactBridge" / "projects-v1"
    if any(p.is_symlink() or p.is_junction() for p in (folder.parent, folder)):
        raise PermissionError("Linked data directory")
    if os.name == "nt":
        from windows_home import ensure_private
        ensure_private(folder)
    else:
        os.umask(0o077)
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        if folder.stat().st_uid != os.getuid() or folder.stat().st_mode & 0o077:
            raise PermissionError("Private user directory required")
    return Projects(folder)


def make_server(store):
    from mcp.server.fastmcp import FastMCP
    from mcp.types import ToolAnnotations
    guide = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    server = FastMCP("Bridge Projects", instructions=guide)
    read = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
    write = ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=True, openWorldHint=False)

    @server.tool(annotations=read)
    def list_projects() -> list[dict[str, object]]:
        """List this local user's project names and IDs."""
        return store.projects()

    @server.tool(annotations=read)
    def get_project(project_id: str) -> dict[str, object]:
        """Read one project's field types, goal and intended use."""
        return store.get(project_id)

    @server.tool(annotations=write)
    def create_project(name: str, goal: str, fields: dict[str, str], destination: str, cadence: str="manual") -> dict[str, object]:
        """Save confirmed settings. No scheduling, network access or replacement."""
        return store.create(name, goal, fields, destination, cadence)

    @server.tool(annotations=write)
    def propose_record(project_id: str, values: dict) -> dict[str, object]:
        """Submit one flat record to local human review. Identical records keep their status."""
        return store.propose(project_id, values)

    @server.tool(annotations=read)
    def get_record_status(project_id: str, record_id: str) -> dict[str, object]:
        """Check a known proposal by project and ID. UTC timestamps. Local approval is not delivery."""
        return store.record_status(project_id, record_id)

    @server.tool(annotations=read)
    def list_approved(project_id: str, after: int=0) -> list[dict[str, object]]:
        """Read up to 50 approved records in sequence order, excluding pending and rejected."""
        return store.approved(project_id, after)

    @server.prompt(name="bridge-projects")
    def guide_project() -> str:
        """Configure a project in your own words."""
        return guide
    return server


if __name__ == "__main__":
    make_server(open_projects()).run(transport="stdio")
