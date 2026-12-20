"""Human-reported assets are separate from observed local counts and remote access."""
GUIDE = "https://raw.githubusercontent.com/cesarriat/dot-artifact-bridge/main/START-HERE.md"
OPTIONS = {
    "es": ("Sin confirmar", "Ya lo tengo", "Me falta"),
    "en": ("Not sure", "I have it", "Missing"),
}


def route(count, dot, artifact, lang):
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
        step = ("Empezá por el Dot en ChatGPT o el Artifact en Claude.",
                "Start with a Dot in ChatGPT or an Artifact in Claude.")
    elif dot == 2:
        step = ("Conservá tu Artifact. Pedile a Claude el mensaje para configurar tu Dot.",
                "Ask Claude to guide Dot setup and keep your Artifact.")
    elif artifact == 2:
        step = ("Conservá tu Dot. Pedí en Claude un Artifact para tu proyecto.",
                "Keep your Dot. Ask Claude for an Artifact for your project.")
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
    if dot == 2 and artifact == 1:
        prompt += (" Conservá mi Artifact. Ayudame a definir un ejemplo de lo que necesita. "
                   "Guiame para configurar el Dot en https://chatgpt.com/dots si está disponible. "
                   "Dame el texto exacto para pegar allí y qué respuesta traer a Claude."
                   if es else " Keep my Artifact. Help me describe one example it needs. "
                   "Guide me through https://chatgpt.com/dots if available. "
                   "Give me the exact Dot prompt and what to bring back to Claude.")
    elif dot == 1 and artifact == 2:
        prompt += (" Conservá mi Dot. Prepará el mensaje para crear un Artifact privado en Claude "
                   "y decime qué respuesta traer al Dot." if es else
                   " Keep my Dot. Draft a prompt for a private Claude Artifact and tell me what to bring back.")
    return project, plan[i] + " " + step[i], prompt
