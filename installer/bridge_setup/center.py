"""Lógica de la ventana, sin interfaz: estado completo, conectar, desconectar y limpieza al desinstalar."""
from . import state
from .clients import Blocked, Status, make_clients
from .inventory import previous_installs, projects_summary, server_health

ORDER = ("claude_desktop", "claude_code", "codex", "chatgpt")


class Center:
    def __init__(self, env):
        self.env = env
        self.clients = make_clients(env)

    def client_statuses(self):
        result = {}
        for key in ORDER:
            try:
                result[key] = self.clients[key].status()
            except Exception as error:  # noqa: BLE001  (una app rara no frena a las demás)
                result[key] = Status(client=key, found=True, state="error", message="cli_failed",
                                     params={"detail": f"{type(error).__name__}: {error}"[:200]})
        return result

    def snapshot(self, health=False):
        data = {"clients": self.client_statuses(), "projects": projects_summary(self.env),
                "previous": previous_installs(self.env)}
        if health:
            data["server"] = server_health(self.env)
        return data

    def act(self, key, action):
        """connect | disconnect. Devuelve (Status, clave de mensaje, parámetros)."""
        client = self.clients[key]
        try:
            result = client.connect() if action == "connect" else client.disconnect()
        except Blocked as blocked:
            current = self.clients[key].status()
            return current, blocked.message, blocked.params
        if action == "disconnect":
            return result, "done_disconnect", {}
        return result, ("restart" if result.restart else None), {}

    def connect_ready(self):
        """Conecta solo las apps listas o desactualizadas; nunca toca conflictos ni instalaciones previas."""
        outcomes = {}
        statuses = self.client_statuses()
        done_codex = False
        for key in ORDER:
            if statuses[key].state not in ("ready", "update"):
                continue
            if key == "chatgpt" and done_codex:
                outcomes[key] = (self.clients[key].status(), None, {})
                continue
            outcomes[key] = self.act(key, "connect")
            done_codex |= key == "codex"
        return outcomes

    def uninstall_cleanup(self):
        """Quita solo las conexiones y Skills creadas por este instalador. Los proyectos quedan."""
        log = []
        for key in ("claude_desktop", "claude_code", "codex"):
            client = self.clients[key]
            try:
                if key == "claude_desktop":
                    from . import configs
                    for path in client.config_paths():
                        try:
                            log.append(f"{key}: {path} -> {configs.json_remove(path)}")
                        except configs.ConfigError as error:
                            log.append(f"{key}: {path} unreadable ({error})")
                else:
                    client.disconnect()
                    log.append(f"{key}: removed")
            except Exception as error:  # noqa: BLE001  (desinstalar nunca se bloquea)
                log.append(f"{key}: {type(error).__name__}: {error}")
        state.record(self.env, "uninstall-cleanup", detail="; ".join(log))
        return log
