"""Textos de la interfaz en español e inglés."""
import locale
import os
import sys

LANGS = ("es", "en")

STRINGS = {
    "es": {
        "app_title": "Revisar propuestas",
        "app_subtitle": "Bridge Projects · revisión local",
        "demo_badge": "DEMO · datos temporales",
        "refresh": "Actualizar",
        "projects": "PROYECTOS",
        "no_projects_title": "Todavía no hay proyectos",
        "no_projects_body": "Pedile a tu asistente algo como: «Quiero usar Bridge Projects con mi aplicación de "
                            "presupuestos. Proponeme qué guardar y esperá mi confirmación.» Cuando lo guarde, "
                            "el proyecto aparece acá.",
        "tab_pending": "Pendientes ({count})",
        "tab_history": "Publicadas ({count})",
        "tab_decisions": "Historial",
        "total_rejected": "Rechazadas ({count})",
        "state_approved": "Aprobada",
        "state_rejected": "Rechazada",
        "decision_col": "Decisión",
        "decided_at": "Revisada",
        "decision_pick": "Elegí una decisión para ver el detalle.",
        "decision_empty": "Acá vas a ver las aprobaciones y los rechazos de este proyecto.",
        "blocked": "Rechazada · sin publicar",
        "available": "Aprobada · publicación local n.º {seq}",
        "receipt_note": "Solo lectura. La publicación local no confirma que otra aplicación la haya importado.",
        "goal": "Objetivo",
        "destination": "Destino",
        "cadence": "Frecuencia",
        "col_received": "Recibida",
        "col_summary": "Resumen",
        "col_seq": "N.º",
        "pick_pending": "Elegí una propuesta de la lista para ver todos sus valores.",
        "pick_history": "Elegí una publicación para ver sus valores.",
        "no_pending": "No hay propuestas pendientes en este proyecto. Cuando tu asistente envíe una, aparece acá.",
        "no_history": "Todavía no hay publicaciones aprobadas en este proyecto.",
        "proposal": "Propuesta",
        "publication": "Publicación n.º {seq}",
        "received_at": "Recibida: {when}",
        "record_id": "ID: {id}",
        "literal_note": "Los valores se muestran tal como llegaron. Nada se ejecuta ni se abre.",
        "approve": "Aprobar",
        "reject": "Rechazar",
        "cancel": "Cancelar",
        "load_more": "Cargar más",
        "confirm_approve_title": "¿Aprobar esta propuesta?",
        "confirm_approve_body": "Se publicará en «{project}» y las aplicaciones conectadas podrán leerla.",
        "confirm_reject_title": "¿Rechazar esta propuesta?",
        "confirm_reject_body": "No se publicará en «{project}». Si vuelve a llegar con los mismos valores, "
                               "seguirá rechazada.",
        "confirm_approve_button": "Sí, aprobar",
        "confirm_reject_button": "Sí, rechazar",
        "approved_ok": "Aprobada y publicada como n.º {seq}.",
        "rejected_ok": "Rechazada. No se publicó.",
        "cancelled": "Sin cambios: la propuesta sigue pendiente.",
        "conflict": "Esa propuesta ya no estaba pendiente (quizás se revisó en otra ventana). La lista se actualizó.",
        "updated_at": "Actualizado {time}",
        "data_location": "Datos locales: {path}",
        "data_demo": "Datos de demostración: se borran al cerrar",
        "error_title": "No se pudieron abrir tus proyectos",
        "error_missing": "La instalación está incompleta: falta el componente de Bridge Projects. "
                         "Reinstalá «Revisar propuestas».",
        "error_permission": "No se pudo abrir la carpeta privada de datos. {detail}",
        "error_storage": "No se pudo leer la base local. Cerrá otras ventanas de revisión y probá de nuevo. {detail}",
        "error_integrity": "Este proyecto no pasó el control de integridad, así que no se muestran sus datos. "
                           "No se cambió nada.",
        "retry": "Reintentar",
        "type_text": "texto",
        "type_number": "número",
        "type_date": "fecha",
        "type_boolean": "sí / no",
        "yes": "Sí",
        "no": "No",
        "more": "50+",
        "language": "Idioma",
    },
    "en": {
        "app_title": "Review proposals",
        "app_subtitle": "Bridge Projects · local review",
        "demo_badge": "DEMO · temporary data",
        "refresh": "Refresh",
        "projects": "PROJECTS",
        "no_projects_title": "No projects yet",
        "no_projects_body": "Ask your assistant something like: “I want to use Bridge Projects with my budgeting "
                            "app. Suggest what to store and wait for my confirmation.” Once it is saved, "
                            "the project appears here.",
        "tab_pending": "Pending ({count})",
        "tab_history": "Published ({count})",
        "tab_decisions": "History",
        "total_rejected": "Rejected ({count})",
        "state_approved": "Approved",
        "state_rejected": "Rejected",
        "decision_col": "Decision",
        "decided_at": "Reviewed",
        "decision_pick": "Select a decision to see the details.",
        "decision_empty": "Approvals and rejections for this project will appear here.",
        "blocked": "Rejected · not published",
        "available": "Approved · local publication #{seq}",
        "receipt_note": "Read only. Local publication does not confirm import by another app.",
        "goal": "Goal",
        "destination": "Destination",
        "cadence": "Cadence",
        "col_received": "Received",
        "col_summary": "Summary",
        "col_seq": "No.",
        "pick_pending": "Choose a proposal from the list to see all of its values.",
        "pick_history": "Choose a publication to see its values.",
        "no_pending": "No pending proposals in this project. When your assistant sends one, it shows up here.",
        "no_history": "No approved publications in this project yet.",
        "proposal": "Proposal",
        "publication": "Publication no. {seq}",
        "received_at": "Received: {when}",
        "record_id": "ID: {id}",
        "literal_note": "Values are shown exactly as received. Nothing is run or opened.",
        "approve": "Approve",
        "reject": "Reject",
        "cancel": "Cancel",
        "load_more": "Load more",
        "confirm_approve_title": "Approve this proposal?",
        "confirm_approve_body": "It will be published in “{project}” and connected apps will be able to read it.",
        "confirm_reject_title": "Reject this proposal?",
        "confirm_reject_body": "It will not be published in “{project}”. If it arrives again with the same values, "
                               "it stays rejected.",
        "confirm_approve_button": "Yes, approve",
        "confirm_reject_button": "Yes, reject",
        "approved_ok": "Approved and published as no. {seq}.",
        "rejected_ok": "Rejected. Nothing was published.",
        "cancelled": "No changes: the proposal is still pending.",
        "conflict": "That proposal was no longer pending (it may have been reviewed in another window). "
                    "The list was refreshed.",
        "updated_at": "Updated {time}",
        "data_location": "Local data: {path}",
        "data_demo": "Demo data: deleted when you close the window",
        "error_title": "Your projects could not be opened",
        "error_missing": "The installation is incomplete: the Bridge Projects component is missing. "
                         "Reinstall “Review proposals”.",
        "error_permission": "The private data folder could not be opened. {detail}",
        "error_storage": "The local database could not be read. Close other review windows and try again. {detail}",
        "error_integrity": "This project failed the integrity check, so its data is not shown. Nothing was changed.",
        "retry": "Try again",
        "type_text": "text",
        "type_number": "number",
        "type_date": "date",
        "type_boolean": "yes / no",
        "yes": "Yes",
        "no": "No",
        "more": "50+",
        "language": "Language",
    },
}

MONTHS = {
    "es": ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"),
    "en": ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
}


def t(lang, key, **values):
    text = STRINGS.get(lang, STRINGS["en"])[key]
    return text.format(**values) if values else text


def detect_language():
    """Spanish when the system uses Spanish, English otherwise."""
    if sys.platform == "win32":
        try:
            import ctypes
            if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x0A:
                return "es"
            return "en"
        except (AttributeError, OSError):
            pass
    for name in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE"):
        value = os.environ.get(name, "")
        if value:
            return "es" if value.lower().startswith("es") else "en"
    try:
        code = locale.getlocale()[0] or ""
    except ValueError:
        code = ""
    return "es" if code.lower().startswith(("es", "spanish")) else "en"
