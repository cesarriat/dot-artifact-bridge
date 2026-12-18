"""Estilo visual: colores, tipografías y estilos ttk (base «clam», igual en Windows y Mac)."""
import sys
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

PALETTE = {
    "bg": "#F3F5F9",
    "surface": "#FFFFFF",
    "border": "#E2E6EE",
    "text": "#111827",
    "muted": "#6B7280",
    "faint": "#9CA3AF",
    "accent": "#4338CA",
    "accent_dark": "#3730A3",
    "accent_soft": "#E0E7FF",
    "header": "#1E1B4B",
    "header_text": "#FFFFFF",
    "header_muted": "#C7D2FE",
    "ok": "#15803D",
    "ok_dark": "#166534",
    "ok_soft": "#DCFCE7",
    "danger": "#B91C1C",
    "danger_dark": "#991B1B",
    "danger_soft": "#FEE2E2",
    "warn": "#92400E",
    "warn_soft": "#FEF3C7",
    "chip": "#EEF2F7",
    "disabled": "#C9CED8",
}

CANDIDATES = {
    "win32": ("Segoe UI Variable Text", "Segoe UI"),
    "darwin": ("SF Pro Text", ".AppleSystemUIFont", "Helvetica Neue", "Helvetica"),
}
FALLBACK = ("Inter", "Noto Sans", "Ubuntu", "Cantarell", "DejaVu Sans", "Liberation Sans")


def pick_family(root):
    available = {name.lower(): name for name in tkfont.families(root)}
    for name in CANDIDATES.get(sys.platform, ()) + FALLBACK:
        if name.lower() in available:
            return available[name.lower()]
    return tkfont.nametofont("TkDefaultFont", root).actual("family")


def apply(root):
    """Configura los estilos y devuelve las tipografías."""
    p = PALETTE
    family = pick_family(root)
    base = 10 if sys.platform != "darwin" else 13
    fonts = {
        "base": tkfont.Font(root, family=family, size=base),
        "small": tkfont.Font(root, family=family, size=base - 1),
        "bold": tkfont.Font(root, family=family, size=base, weight="bold"),
        "value": tkfont.Font(root, family=family, size=base + 1),
        "title": tkfont.Font(root, family=family, size=base + 5, weight="bold"),
        "h2": tkfont.Font(root, family=family, size=base + 3, weight="bold"),
        "caps": tkfont.Font(root, family=family, size=base - 1, weight="bold"),
    }
    for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
        try:
            tkfont.nametofont(name, root).configure(family=family, size=base)
        except tk.TclError:
            pass
    root.configure(background=p["bg"])
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", background=p["bg"], foreground=p["text"], font=fonts["base"],
                    bordercolor=p["border"], focuscolor=p["accent"], troughcolor=p["bg"])
    style.configure("TFrame", background=p["bg"])
    style.configure("Surface.TFrame", background=p["surface"])
    style.configure("TLabel", background=p["bg"], foreground=p["text"])
    style.configure("Muted.TLabel", foreground=p["muted"])
    style.configure("Caps.TLabel", foreground=p["muted"], font=fonts["caps"])
    style.configure("H1.TLabel", font=fonts["title"])
    style.configure("Surface.TLabel", background=p["surface"])
    style.configure("SurfaceMuted.TLabel", background=p["surface"], foreground=p["muted"], font=fonts["small"])
    style.configure("SurfaceH2.TLabel", background=p["surface"], font=fonts["h2"])
    style.configure("Field.TLabel", background=p["surface"], font=fonts["bold"])
    style.configure("Value.TLabel", background=p["surface"], font=fonts["value"])
    style.configure("Chip.TLabel", background=p["chip"], foreground=p["muted"], font=fonts["small"],
                    padding=(6, 1))
    style.configure("Status.TLabel", background=p["surface"], foreground=p["muted"], font=fonts["small"],
                    padding=(14, 6))
    style.configure("StatusOk.TLabel", background=p["ok_soft"], foreground=p["ok_dark"], font=fonts["small"],
                    padding=(14, 6))
    style.configure("StatusWarn.TLabel", background=p["warn_soft"], foreground=p["warn"], font=fonts["small"],
                    padding=(14, 6))
    style.configure("StatusError.TLabel", background=p["danger_soft"], foreground=p["danger_dark"],
                    font=fonts["small"], padding=(14, 6))

    def button(name, bg, fg, hover, border=None, pad=(16, 8), font=None):
        style.configure(name, background=bg, foreground=fg, bordercolor=border or bg, lightcolor=bg,
                        darkcolor=bg, borderwidth=1, focusthickness=1, focuscolor=fg, padding=pad,
                        font=font or fonts["bold"], anchor="center")
        style.map(name,
                  background=[("disabled", p["chip"]), ("pressed", hover), ("active", hover)],
                  foreground=[("disabled", p["disabled"])],
                  bordercolor=[("disabled", p["chip"]), ("focus", p["accent"])],
                  lightcolor=[("disabled", p["chip"]), ("active", hover)],
                  darkcolor=[("disabled", p["chip"]), ("active", hover)])

    button("Approve.TButton", p["ok"], "#FFFFFF", p["ok_dark"])
    button("Reject.TButton", p["danger"], "#FFFFFF", p["danger_dark"])
    button("Primary.TButton", p["accent"], "#FFFFFF", p["accent_dark"])
    button("Ghost.TButton", p["surface"], p["text"], p["chip"], border=p["border"])
    button("Link.TButton", p["bg"], p["accent"], p["accent_soft"], pad=(10, 5), font=fonts["base"])
    button("Tab.TButton", p["bg"], p["muted"], p["chip"], pad=(14, 7), font=fonts["bold"])
    button("TabOn.TButton", p["surface"], p["accent"], p["surface"], border=p["border"], pad=(14, 7))
    button("Head.TButton", p["header"], p["header_text"], p["accent_dark"], border="#3B3A7A", pad=(12, 5),
           font=fonts["base"])
    button("HeadOn.TButton", p["header_text"], p["header"], p["header_text"], pad=(12, 5))

    rowheight = int(fonts["base"].metrics("linespace") * 2.0)
    style.configure("Treeview", background=p["surface"], fieldbackground=p["surface"], foreground=p["text"],
                    bordercolor=p["border"], lightcolor=p["surface"], darkcolor=p["surface"], borderwidth=0,
                    rowheight=rowheight, font=fonts["base"])
    style.map("Treeview", background=[("selected", p["accent_soft"])], foreground=[("selected", p["text"])])
    style.configure("Treeview.Heading", background=p["surface"], foreground=p["muted"], font=fonts["caps"],
                    bordercolor=p["border"], lightcolor=p["surface"], darkcolor=p["surface"], relief="flat",
                    padding=(8, 6))
    style.map("Treeview.Heading", background=[("active", p["chip"])])
    style.configure("Side.Treeview", background=p["bg"], fieldbackground=p["bg"],
                    rowheight=int(rowheight * 1.1))
    style.map("Side.Treeview", background=[("selected", p["surface"])], foreground=[("selected", p["accent"])])
    style.layout("Side.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    style.configure("Vertical.TScrollbar", background=p["chip"], troughcolor=p["surface"],
                    bordercolor=p["surface"], lightcolor=p["chip"], darkcolor=p["chip"], arrowcolor=p["muted"],
                    gripcount=0)
    style.map("Vertical.TScrollbar", background=[("active", p["border"])])
    return fonts
