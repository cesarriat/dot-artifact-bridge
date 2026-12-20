"""Human-reported assets are separate from observed local counts and remote access."""
GUIDE = "https://raw.githubusercontent.com/cesarriat/dot-artifact-bridge/main/START-HERE.md"
OPTIONS = {
    "es": ("Sin confirmar", "Ya lo tengo", "Me falta"),
    "en": ("Not sure", "I have it", "Missing"),
}


CLIENTS = {
    "codex": "Codex", "claude_desktop": "Claude Desktop",
    "claude_code": "Claude Code", "chatgpt": "ChatGPT Desktop",
}


def local_hint(states, lang):
    """Only pass allowlisted labels, never paths, tool errors or account data."""
    es = lang == "es"
    if states is None:
        return "Configuración local sin verificar." if es else "Local setup unknown."
    names = [name for key, name in CLIENTS.items() if states.get(key) == "connected"]
    ready = [name for key, name in CLIENTS.items() if states.get(key) == "ready"]
    if names:
        label = ", ".join(names)
        line = (f"Configuración local detectada en {label}. Falta verificar acceso en el chat."
                if es else f"Local settings found for {label}. Chat access still needs checking.")
        if ready:
            other = ", ".join(ready)
            line += (f" Para sumar otra app, tocá Conectar solo en su fila ({other}). No hace falta reinstalar."
                     if es else f" To add another app, click Connect only on its row ({other}). No reinstall needed.")
        if states.get("codex") == "connected":
            return line + (" Si el chat no puede consultar Bridge, probá Codex → Esta computadora."
                           if es else " If this chat cannot query Bridge, try Codex → This computer.")
        return line + (" Si hace falta, usá una de esas apps." if es else " If needed, use one of those apps.")
    if any(states.get(k) in ("previous", "conflict", "error", "blocked", "update") for k in CLIENTS):
        return ("Revisá el estado de la app elegida antes de cambiarla. No reinstales."
                if es else "Check the selected app’s status before making changes. Do not reinstall.")
    if any(states.get(k) == "ready" for k in CLIENTS):
        return ("Si necesitás acceso local, elegí una sola app lista y tocá Conectar."
                if es else "If you need local access, select one ready app and click Connect.")
    return ("No se detectó una configuración local compatible. Podés planificar en este chat."
            if es else "No supported local setup detected. You can plan in this chat.")


def route(count, dot, artifact, lang, states=None):
    if dot not in range(3) or artifact not in range(3) or lang not in OPTIONS:
        raise ValueError("Unknown selection")
    es = lang == "es"
    if count is None:
        project = "Proyectos locales sin verificar" if es else "Local projects unknown"
    elif count == 0:
        project = "Sin proyectos locales" if es else "No local projects"
    else:
        project = f"Proyectos locales: {count}" if es else f"Local projects: {count}"
    if count == 0:
        plan = ("Describí qué querés intercambiar. Tu asistente puede preparar el primer proyecto.",
                "Describe what you want to share. Your assistant can plan the first project.")
    elif count is None:
        plan = ("Buscá tu proyecto por nombre antes de crear otro.",
                "Look up your project by name before creating another one.")
    else:
        plan = ("Elegí tu proyecto por nombre para conservar sus campos.",
                "Choose your project by name to keep its fields.")
    if not dot or not artifact:
        step = ("Indicá qué tenés o dejá la duda para el chat.",
                "Choose what you have or leave unknowns for the chat.")
    elif dot == artifact == 2:
        step = ("Empezá por describir tu objetivo en este chat.",
                "Describe your goal in this chat first.")
    elif dot == 2:
        step = ("Conservá tu Artifact. Usá un ejemplo para definir la tarea del Dot.",
                "Keep your Artifact and define the Dot task with one example.")
    elif artifact == 2:
        step = ("Conservá tu Dot. Definí qué debería mostrar el Artifact.",
                "Keep your Dot. Decide what the Artifact should display.")
    else:
        step = ("Conservá ambos. Comprobá el acceso de cada uno por separado.",
                "Keep both. Check access for each separately.")
    i = 0 if es else 1
    dot_label, art_label = OPTIONS[lang][dot], OPTIONS[lang][artifact]
    prompt = (f"Leé {GUIDE} y guiame desde este chat. {project}. Dot: {dot_label}. "
              f"Artifact: {art_label}. Son datos declarados. Revisá solo las herramientas disponibles, "
              "sin cambios. Reutilizá lo existente. Dame un solo paso y el texto para el otro chat si hace falta."
              if es else
              f"Read {GUIDE} and guide me from this chat. {project}. Dot: {dot_label}. "
              f"Artifact: {art_label}. These are reported facts. Check available tools read-only. "
              "Reuse existing work. Give one step and a handoff prompt if needed.")
    prompt += " " + local_hint(states, lang)
    prompt += (" Primero comprobá si podés resolver este paso acá. Para consultar el proyecto usá "
               "list_projects en modo lectura si está disponible. Una terminal en la nube no es mi notebook. "
               "Solo si falta acceso, indicame por qué, dónde continuar y qué pegar. No ejecutes archivos."
               if es else " First check whether you can do this step here. Use list_projects read-only for "
               "project lookup if available. A cloud shell is not my computer. Only if needed, explain why, "
               "where to continue and what to paste. Do not execute files.")
    if dot == 2 and artifact == 1:
        prompt += (" Conservá mi Artifact. Ayudame a definir un ejemplo de lo que necesita. "
                   "Guiame para configurar el Dot en https://chatgpt.com/dots si está disponible. "
                   "Dame el texto exacto para pegar allí y qué resultado conservar."
                   if es else " Keep my Artifact. Help me describe one example it needs. "
                   "Guide me through https://chatgpt.com/dots if available. "
                   "Give me the exact Dot prompt and what result to keep.")
    elif dot == 1 and artifact == 2:
        prompt += (" Conservá mi Dot. Prepará el mensaje para crear un Artifact privado en Claude "
                   "y decime qué respuesta traer al Dot." if es else
                   " Keep my Dot. Draft a prompt for a private Claude Artifact and tell me what to bring back.")
    return project, plan[i] + " " + step[i], prompt
