"""Convierte valores guardados en texto literal y legible. Nunca interpreta su contenido."""
from datetime import date, datetime, timezone

from .i18n import MONTHS, t

TYPE_KEYS = {"text": "type_text", "number": "type_number", "date": "type_date", "boolean": "type_boolean"}


def safe_text(value, limit=None):
    """Texto literal: cualquier carácter invisible o de control se muestra como \\uXXXX."""
    text = value if isinstance(value, str) else str(value)
    out = "".join(ch if ch.isprintable() else f"\\u{ord(ch):04x}" for ch in text)
    if limit and len(out) > limit:
        out = out[: limit - 1].rstrip() + "…"
    return out


def humanize(key):
    """precio_unitario -> Precio unitario (el identificador real se muestra aparte)."""
    if key == "usd":
        return "USD"
    words = safe_text(key).replace("_", " ").strip()
    return words[:1].upper() + words[1:] if words else "—"


def type_label(lang, kind):
    key = TYPE_KEYS.get(kind)
    return t(lang, key) if key else safe_text(kind)


def _group(digits, sep):
    head = len(digits) % 3 or 3
    parts = [digits[:head]] + [digits[i:i + 3] for i in range(head, len(digits), 3)]
    return sep.join(parts)


def format_number(value, lang):
    """Valor exacto (sin redondeos) con separadores de miles del idioma."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return safe_text(value)
    raw = str(value) if isinstance(value, int) else repr(value)
    if "e" in raw or "n" in raw:  # exponentes, inf o nan: tal cual
        return raw
    sign = "-" if raw.startswith("-") else ""
    whole, _, frac = raw.lstrip("-").partition(".")
    thousands, decimal = (".", ",") if lang == "es" else (",", ".")
    text = sign + _group(whole, thousands)
    return text + (decimal + frac if frac else "")


def format_date(value, lang, iso=True):
    try:
        day = date.fromisoformat(value)
    except (TypeError, ValueError):
        return safe_text(value)
    text = f"{day.day} {MONTHS[lang][day.month - 1]} {day.year}"
    return f"{text}  ({day.isoformat()})" if iso else text


def format_value(kind, value, lang, short=False):
    if value is None:
        return "—"
    if kind == "boolean" and isinstance(value, bool):
        return t(lang, "yes") if value else t(lang, "no")
    if kind == "number":
        return format_number(value, lang)
    if kind == "date":
        return format_date(value, lang, iso=not short)
    return safe_text(value)


def short_value(kind, value, lang, limit=40):
    return safe_text(format_value(kind, value, lang, short=True), limit)


ORDER = {"text": 0, "number": 1, "date": 2, "boolean": 3}


def ordered_fields(fields):
    """Primero los textos (lo que identifica el registro), después números, fechas y sí/no.
    Dentro de cada tipo se respeta el orden guardado."""
    items = list(fields.items())
    return dict(sorted(items, key=lambda item: (ORDER.get(item[1], 4), items.index(item))))


def summary(fields, values, lang, limit=90):
    """Una línea para las listas: primero los textos más descriptivos, después un número o fecha."""
    def rank(item):
        index, (key, kind) = item
        value = values.get(key)
        short = kind == "text" and isinstance(value, str) and len(value.strip()) <= 3
        return (4 if short else ORDER.get(kind, 4), index)
    ordered = sorted(enumerate(fields.items()), key=rank)
    parts = [short_value(kind, values[key], lang, 32) for _, (key, kind) in ordered if key in values][:3]
    return safe_text(" · ".join(parts), limit) or "—"


def decision_summary(fields, values, lang):
    """Keep the currency and amount together even in a narrow history column."""
    if fields.get("usd") == "number" and "usd" in values:
        return "USD " + short_value("number", values["usd"], lang)
    return summary(fields, values, lang)


def format_timestamp(value, lang, *, compact=False):
    """SQLite guarda CURRENT_TIMESTAMP en UTC; se muestra en la hora local."""
    try:
        moment = datetime.strptime(value, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).astimezone()
    except (TypeError, ValueError):
        return safe_text(value or "—")
    if compact:
        return moment.strftime("%Y-%m-%d")
    month = MONTHS[lang][moment.month - 1]
    if lang == "es":
        return f"{moment.day} {month} {moment.year}, {moment:%H:%M}"
    return f"{month} {moment.day}, {moment.year}, {moment:%H:%M}"


def short_id(record_id):
    return safe_text(record_id)[:12]
