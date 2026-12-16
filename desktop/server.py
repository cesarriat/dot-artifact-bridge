"""Claude Desktop entry point. No sockets, credentials, shell, or review actions."""
import os
from pathlib import Path
import sys

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
from dot_artifact_bridge.pilot_mcp import make_server, open_store


def private_data():
    # Same fixed location as Bridge Local, never a previous tunnel pilot.
    base = Path(os.environ["LOCALAPPDATA"]) if os.name == "nt" else Path.home()
    root = base / "DotArtifactBridge" / "local-02"
    data = root / "synthetic"
    if os.name != "nt":
        os.umask(0o077)
    for path in (root.parent, root, data):
        if path.is_symlink() or path.is_junction():
            raise PermissionError("Bridge data directory must not be a link")
        if path == root and path.exists() and any(path.iterdir()):
            marker = root / ".bridge-local"
            if marker.is_symlink() or not marker.is_file() or marker.read_text() != "0.2.0":
                raise PermissionError("Unrecognized installation. Existing files preserved.")
        if path == root and os.name == "nt":
            from windows_home import ensure_private
            ensure_private(path)
        else:
            path.mkdir(mode=0o700, exist_ok=True)
            if os.name != "nt" and path != root.parent:
                if path.stat().st_uid != os.getuid() or path.stat().st_mode & 0o077:
                    raise PermissionError("Use a private Bridge directory")
        if path == root and not (root / ".bridge-local").exists():
            (root / ".bridge-local").write_text("0.2.0")
    if any(p.is_symlink() or p.is_junction() for p in data.iterdir()):
        raise PermissionError("Linked files not supported in Bridge data directory")
    return data


def main():
    server = make_server(open_store(private_data()))

    @server.prompt(name="bridge-onboarding")
    def onboarding() -> str:
        """How to use the local Bridge. Guía de uso del Bridge local."""
        return (SOURCE / "SKILL.md").read_text(encoding="utf-8")

    server.run(transport="stdio")


if __name__ == "__main__":
    main()
