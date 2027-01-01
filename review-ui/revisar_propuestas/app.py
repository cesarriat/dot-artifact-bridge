"""Ventana nativa «Revisar propuestas» (Tkinter). Sin navegador ni servicio web.

Solo esta ventana decide: cada aprobación o rechazo pide una confirmación explícita.
Cancelar o cerrar deja la propuesta pendiente. Ante un conflicto se actualiza la lista
y no se reintenta la decisión.
"""
from datetime import datetime
from pathlib import Path
import sys
import tkinter as tk
from tkinter import ttk

from . import APP_NAME, __version__
from . import formatting as fmt
from . import i18n, theme
from .backend import BackendError, ReviewConflict
from .settings import MemorySettings

REFRESH_MS = 15000
FOCUS_REFRESH_S = 3
ASSETS = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1])) / "assets"


def _autohide(scrollbar):
    """Muestra la barra de desplazamiento solo cuando hace falta."""
    def update(first, last):
        if float(first) <= 0.0 and float(last) >= 1.0:
            scrollbar.grid_remove()
        else:
            scrollbar.grid()
        scrollbar.set(first, last)
    return update


def _card(parent):
    p = theme.PALETTE
    return tk.Frame(parent, bg=p["surface"], highlightthickness=1, highlightbackground=p["border"],
                    highlightcolor=p["border"], bd=0)


class DetailPanel(tk.Frame):
    """Todos los valores de un registro, como texto literal."""

    def __init__(self, parent, app, actions):
        p = theme.PALETTE
        super().__init__(parent, bg=p["surface"], highlightthickness=1, highlightbackground=p["border"],
                         highlightcolor=p["border"], bd=0)
        self.app = app
        self.labels = []
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        head = ttk.Frame(self, style="Surface.TFrame", padding=(20, 16, 20, 6))
        head.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.title = ttk.Label(head, style="SurfaceH2.TLabel")
        self.title.pack(anchor="w")
        self.meta = ttk.Label(head, style="SurfaceMuted.TLabel", justify="left")
        self.meta.pack(anchor="w", pady=(3, 0))
        self.canvas = tk.Canvas(self, bg=p["surface"], highlightthickness=0, bd=0)
        self.scroll = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=_autohide(self.scroll))
        self.inner = ttk.Frame(self.canvas, style="Surface.TFrame", padding=(20, 0, 20, 12))
        self.window = self.canvas.create_window(0, 0, window=self.inner, anchor="nw")
        self.canvas.grid(row=1, column=0, sticky="nsew")
        self.scroll.grid(row=1, column=1, sticky="ns")
        self.inner.bind("<Configure>", lambda _e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self._resize)
        for widget in (self.canvas, self.inner):
            widget.bind("<Enter>", self._bind_wheel)
            widget.bind("<Leave>", self._unbind_wheel)
        self.note = ttk.Label(self, style="SurfaceMuted.TLabel", padding=(20, 4, 20, 6))
        self.note.grid(row=2, column=0, columnspan=2, sticky="ew")
        self.buttons = []
        if actions:
            tk.Frame(self, height=1, bg=p["border"]).grid(row=3, column=0, columnspan=2, sticky="ew")
            bar = ttk.Frame(self, style="Surface.TFrame", padding=(20, 12, 20, 16))
            bar.grid(row=4, column=0, columnspan=2, sticky="ew")
            self.approve_button = ttk.Button(bar, text=app.t("approve"), style="Approve.TButton",
                                             command=lambda: app.decide("approve"))
            self.reject_button = ttk.Button(bar, text=app.t("reject"), style="Reject.TButton",
                                            command=lambda: app.decide("reject"))
            self.cancel_button = ttk.Button(bar, text=app.t("cancel"), style="Ghost.TButton",
                                            command=app.cancel_selection)
            self.approve_button.pack(side="left")
            self.reject_button.pack(side="left", padx=(10, 0))
            self.cancel_button.pack(side="right")
            self.buttons = [self.approve_button, self.reject_button, self.cancel_button]
        self.clear("")

    def _resize(self, event):
        self.canvas.itemconfigure(self.window, width=event.width)
        self.note.configure(wraplength=max(event.width - self.app.px(60), 120))
        for label in self.labels:
            label.configure(wraplength=max(event.width - 48, 120))

    def _wheel(self, event):
        if self.canvas.yview() == (0.0, 1.0):
            return
        if getattr(event, "num", None) in (4, 5):
            step = -1 if event.num == 4 else 1
        elif sys.platform == "darwin":
            step = -event.delta
        else:
            step = -int(event.delta / 120) or (-1 if event.delta > 0 else 1)
        self.canvas.yview_scroll(step, "units")

    def _bind_wheel(self, _event):
        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.canvas.bind_all(sequence, self._wheel)

    def _unbind_wheel(self, _event):
        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.canvas.unbind_all(sequence)

    def _set_buttons(self, enabled):
        for button in self.buttons:
            button.state(["!disabled"] if enabled else ["disabled"])

    def clear(self, message):
        for child in self.inner.winfo_children():
            child.destroy()
        self.labels = []
        self.title.configure(text="")
        self.meta.configure(text=message, wraplength=self.app.px(360))
        self.note.configure(text="")
        self._set_buttons(False)
        self.canvas.yview_moveto(0)

    def show(self, project, record, published):
        app, p = self.app, theme.PALETTE
        self.clear("")
        if "reviewed" in record:
            key = "blocked" if record["status"] == "rejected" else "available"
            self.title.configure(text=app.t(key, seq=record["publication_seq"]))
        elif published:
            self.title.configure(text=app.t("publication", seq=record.get("publication_seq")))
        else:
            self.title.configure(text=app.t("proposal"))
        self.meta.configure(text=" · ".join([
            app.t("received_at", when=fmt.format_timestamp(record.get("created"), app.lang)),
            app.t("record_id", id=fmt.short_id(record.get("id", "")))]), wraplength=0)
        values = record.get("values") or {}
        fields = dict(project.get("fields") or {})
        for key in values:
            fields.setdefault(key, "text")
        width = max(self.canvas.winfo_width() - 48, 320)
        for key, kind in fmt.ordered_fields(fields).items():
            row = ttk.Frame(self.inner, style="Surface.TFrame")
            row.pack(fill="x", pady=(12, 0))
            top = ttk.Frame(row, style="Surface.TFrame")
            top.pack(fill="x")
            name = fmt.humanize(key)
            ttk.Label(top, text=name, style="Field.TLabel").pack(side="left")
            ttk.Label(top, text=fmt.type_label(app.lang, kind), style="Chip.TLabel").pack(side="left", padx=(8, 0))
            if name.lower() != fmt.safe_text(key).lower():
                ttk.Label(top, text=fmt.safe_text(key), style="SurfaceMuted.TLabel").pack(side="right")
            value = ttk.Label(row, text=fmt.format_value(kind, values.get(key), app.lang), style="Value.TLabel",
                              justify="left", wraplength=width)
            value.pack(fill="x", anchor="w", pady=(4, 0))
            self.labels.append(value)
            tk.Frame(row, height=1, bg=p["border"]).pack(fill="x", pady=(12, 0))
        if record.get("reviewed"):
            when = fmt.format_timestamp(record["reviewed"], app.lang)
            self.note.configure(text=f"{app.t('decided_at')}: {when}  ·  {app.t('receipt_note')}")
        else:
            self.note.configure(text=app.t("literal_note"))
        self._set_buttons(True)
        self.canvas.yview_moveto(0)

    def value_texts(self):
        return [label.cget("text") for label in self.labels]


class ConfirmDialog(tk.Toplevel):
    """Confirmación explícita. Escape, cerrar o «Cancelar» no cambian nada."""

    def __init__(self, app, decision, project, record):
        p = theme.PALETTE
        super().__init__(app.root)
        self.result = False
        self.withdraw()
        self.transient(app.root)
        self.configure(bg=p["surface"])
        self.resizable(False, False)
        approve = decision == "approve"
        title = app.t("confirm_approve_title" if approve else "confirm_reject_title")
        self.title(title)
        body = ttk.Frame(self, style="Surface.TFrame", padding=(26, 22, 26, 18))
        body.pack(fill="both", expand=True)
        ttk.Label(body, text=title, style="SurfaceH2.TLabel").pack(anchor="w")
        name = fmt.safe_text(project.get("name", ""), 80)
        message = app.t("confirm_approve_body" if approve else "confirm_reject_body", project=name)
        ttk.Label(body, text=message, style="Surface.TLabel", wraplength=app.px(440), justify="left").pack(
            anchor="w", pady=(8, 12))
        box = tk.Frame(body, bg=p["chip"], padx=14, pady=10)
        box.pack(fill="x")
        fields = fmt.ordered_fields(project.get("fields") or {})
        values = record.get("values") or {}
        for count, (key, kind) in enumerate(fields.items()):
            if count == 5:
                tk.Label(box, text="…", bg=p["chip"], fg=p["muted"], font=app.fonts["small"]).pack(anchor="w")
                break
            line = f"{fmt.humanize(key)}: {fmt.short_value(kind, values.get(key), app.lang, 70)}"
            tk.Label(box, text=line, bg=p["chip"], fg=p["text"], font=app.fonts["base"], anchor="w",
                     justify="left", wraplength=app.px(420)).pack(anchor="w")
        bar = ttk.Frame(body, style="Surface.TFrame", padding=(0, 18, 0, 0))
        bar.pack(fill="x")
        self.confirm_button = ttk.Button(
            bar, text=app.t("confirm_approve_button" if approve else "confirm_reject_button"),
            style="Approve.TButton" if approve else "Reject.TButton", command=self.accept)
        self.cancel_button = ttk.Button(bar, text=app.t("cancel"), style="Ghost.TButton", command=self.cancel)
        self.confirm_button.pack(side="right")
        self.cancel_button.pack(side="right", padx=(0, 10))
        self.protocol("WM_DELETE_WINDOW", self.cancel)
        self.bind("<Escape>", lambda _e: self.cancel())
        self.update_idletasks()
        root = app.root
        x = root.winfo_rootx() + max((root.winfo_width() - self.winfo_reqwidth()) // 2, 0)
        y = root.winfo_rooty() + max((root.winfo_height() - self.winfo_reqheight()) // 3, 0)
        self.geometry(f"+{x}+{y}")
        self.deiconify()
        self.grab_set()
        self.cancel_button.focus_set()
        self._focus_after = None
        if self.tk.call("tk", "windowingsystem") == "win32":
            # Windows can move focus back to the dialog during activation.
            self._focus_after = self.after_idle(self.cancel_button.focus_force)

    def destroy(self):
        if getattr(self, "_focus_after", None):
            self.after_cancel(self._focus_after)
            self._focus_after = None
        super().destroy()

    def accept(self):
        self.result = True
        self.destroy()

    def cancel(self):
        self.result = False
        self.destroy()

    def run(self):
        self.wait_window()
        return self.result


class App:
    def __init__(self, root, service, *, lang="es", settings=None, demo=False):
        self.root = root
        self.service = service
        self.lang = lang if lang in i18n.LANGS else "es"
        self.settings = settings or MemorySettings(self.lang)
        self.demo = demo
        self.fonts = theme.apply(root)
        self.project_id = None
        self.project = None
        self.view = "pending"
        self.pending_rows = {}
        self.history_rows = {}
        self.decision_rows = {}
        self.history_for = None
        self.location = ""
        self.busy = False
        self.syncing = False
        self.last_refresh = 0.0
        self.confirm = self._confirm_dialog
        self._status_after = None
        self._sidebar_signature = None
        self._sync_after = None
        self._pending_for = None
        # Windows con escala 125-200 %: las medidas en píxeles crecen igual que el texto.
        self.scale = max(1.0, self.root.winfo_fpixels("1i") / 96.0)
        screen_w, screen_h = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.minsize(min(self.px(980), screen_w - 40), min(self.px(620), screen_h - 80))
        width = min(self.px(1240), max(screen_w - 80, 640))
        height = min(self.px(780), max(screen_h - 120, 480))
        self.root.geometry(f"{width}x{height}")
        self._set_icon()
        self._build()
        self.refresh()
        self._tick_after = self.root.after(REFRESH_MS, self._tick)
        self.root.bind("<FocusIn>", self._on_focus, add="+")
        self.root.bind("<Destroy>", self._on_destroy, add="+")
        for sequence in ("<F5>", "<Control-r>", "<Command-r>"):
            try:
                self.root.bind_all(sequence, lambda _e: self.refresh_clicked())
            except tk.TclError:
                pass

    # ---------- textos y construcción ----------
    def px(self, value):
        return int(round(value * self.scale))

    def t(self, key, **values):
        return i18n.t(self.lang, key, **values)

    def _set_icon(self):
        try:
            self._icon = tk.PhotoImage(master=self.root, file=str(ASSETS / "icon.png"))
            self.root.iconphoto(True, self._icon)
        except tk.TclError:
            pass
        if sys.platform == "win32" and (ASSETS / "icon.ico").exists():
            try:
                self.root.iconbitmap(default=str(ASSETS / "icon.ico"))
            except tk.TclError:
                pass

    def _build(self):
        p = theme.PALETTE
        suffix = " · DEMO" if self.demo else ""
        self.root.title(f"{self.t('app_title')}{suffix}")
        self.shell = ttk.Frame(self.root)
        self.shell.pack(fill="both", expand=True)
        self._build_header()
        self._build_status()
        body = ttk.Frame(self.shell)
        body.pack(fill="both", expand=True)
        body.columnconfigure(2, weight=1)
        body.rowconfigure(0, weight=1)
        self._build_sidebar(body)
        tk.Frame(body, width=1, bg=p["border"]).grid(row=0, column=1, sticky="ns")
        self._build_main(body)

    def _build_header(self):
        p, f = theme.PALETTE, self.fonts
        head = tk.Frame(self.shell, bg=p["header"], padx=20, pady=12)
        head.pack(fill="x")
        q = self.px
        try:
            original = tk.PhotoImage(master=self.root, file=str(ASSETS / "icon.png"))
            self.header_logo = original.subsample(max(1, round(original.width() / self.px(44))))
        except tk.TclError:
            # A decorative image must not prevent local review or setup.
            self.header_logo = None
        else:
            logo = tk.Label(head, image=self.header_logo, bg=p["header"], borderwidth=0)
            logo.pack(side="left")
        titles = tk.Frame(head, bg=p["header"])
        titles.pack(side="left", padx=(12, 0))
        tk.Label(titles, text=self.t("app_title"), font=f["h2"], bg=p["header"], fg=p["header_text"]).pack(anchor="w")
        tk.Label(titles, text=self.t("app_subtitle"), font=f["small"], bg=p["header"],
                 fg=p["header_muted"]).pack(anchor="w")
        if self.demo:
            tk.Label(head, text=self.t("demo_badge"), font=f["caps"], bg=p["warn_soft"], fg=p["warn"],
                     padx=10, pady=3).pack(side="left", padx=18)
        right = tk.Frame(head, bg=p["header"])
        right.pack(side="right")
        self.refresh_button = ttk.Button(right, text=self.t("refresh"), style="Head.TButton",
                                         command=self.refresh_clicked)
        self.refresh_button.pack(side="right", padx=(14, 0))
        langs = tk.Frame(right, bg=p["header"])
        langs.pack(side="right")
        tk.Label(langs, text=self.t("language"), font=f["small"], bg=p["header"],
                 fg=p["header_muted"]).pack(side="left", padx=(0, 8))
        self.lang_buttons = {}
        for code in i18n.LANGS:
            button = ttk.Button(langs, text=code.upper(), width=3,
                                style="HeadOn.TButton" if code == self.lang else "Head.TButton",
                                command=lambda c=code: self.set_language(c))
            button.pack(side="left")
            self.lang_buttons[code] = button

    def _build_sidebar(self, body):
        p = theme.PALETTE
        side = ttk.Frame(body, padding=(14, 18, 10, 12))
        side.grid(row=0, column=0, sticky="ns")
        side.rowconfigure(1, weight=1)
        ttk.Label(side, text=self.t("projects"), style="Caps.TLabel").grid(row=0, column=0, sticky="w",
                                                                         padx=(8, 0), pady=(0, 8))
        self.side_tree = ttk.Treeview(side, style="Side.Treeview", columns=("count",), show="tree",
                                      selectmode="browse")
        self.side_tree.column("#0", width=self.px(238), stretch=True)
        self.side_tree.column("count", width=self.fonts["bold"].measure("50+") + self.px(18), anchor="e",
                              stretch=False)
        self.side_tree.tag_configure("pending", font=self.fonts["bold"])
        self.side_tree.tag_configure("broken", foreground=p["danger"])
        self.side_tree.grid(row=1, column=0, sticky="ns")
        self.side_tree.bind("<<TreeviewSelect>>", self._on_project_select)

    def _build_main(self, body):
        main = ttk.Frame(body, padding=(22, 16, 22, 14))
        main.grid(row=0, column=2, sticky="nsew")
        main.columnconfigure(0, weight=1)
        main.rowconfigure(3, weight=1)
        self.project_title = ttk.Label(main, style="H1.TLabel")
        self.project_title.grid(row=0, column=0, sticky="w")
        self.project_meta = ttk.Label(main, style="Muted.TLabel", justify="left")
        self.project_meta.grid(row=1, column=0, sticky="ew", pady=(4, 12))
        main.bind("<Configure>", lambda e: self.project_meta.configure(wraplength=max(e.width - self.px(44), 300)))
        tabs = ttk.Frame(main)
        tabs.grid(row=2, column=0, sticky="w", pady=(0, 10))
        self.tab_buttons = {
            "pending": ttk.Button(tabs, style="TabOn.TButton", command=lambda: self.show_view("pending")),
            "decisions": ttk.Button(tabs, text=self.t("tab_decisions"), style="Tab.TButton",
                                    command=lambda: self.show_view("decisions")),
            "history": ttk.Button(tabs, style="Tab.TButton",
                                  command=lambda: self.show_view("history")),
        }
        self.tab_buttons["pending"].pack(side="left")
        self.tab_buttons["history"].pack(side="left", padx=(6, 0))
        self.tab_buttons["decisions"].pack(side="left", padx=(6, 0))
        self.rejected_count = tk.Label(tabs, font=self.fonts["bold"], bg=theme.PALETTE["danger_soft"],
                                       fg=theme.PALETTE["danger_dark"], padx=10, pady=5)
        self.rejected_count.pack(side="left", padx=(12, 0))
        self.tabs = tabs
        stack = ttk.Frame(main)
        stack.grid(row=3, column=0, sticky="nsew")
        stack.columnconfigure(0, weight=1)
        stack.rowconfigure(0, weight=1)
        self.pending_view = self._build_records(stack, published=False)
        self.history_view = self._build_records(stack, published=True)
        self.decision_view = self._build_records(stack, published=True, decisions=True)
        self.decision_rows = {}
        self.message_view = self._build_message(stack)

    def _build_records(self, parent, published, decisions=False):
        frame = ttk.Frame(parent)
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1, minsize=self.px(300), uniform="records")
        frame.columnconfigure(1, weight=1, minsize=self.px(380), uniform="records")
        frame.rowconfigure(0, weight=1)
        card = _card(frame)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        card.columnconfigure(0, weight=1)
        card.rowconfigure(0, weight=1)
        columns = ("seq", "received", "summary") if published else ("received", "summary")
        tree = ttk.Treeview(card, columns=columns, show="headings", selectmode="browse")
        if decisions:
            tree.heading("seq", text=self.t("decision_col"), anchor="w")
            tree.column("seq", width=self.fonts["bold"].measure("Rechazada") + self.px(20), stretch=False)
            tree.tag_configure("rejected", foreground=theme.PALETTE["danger_dark"],
                               background=theme.PALETTE["danger_soft"])
            tree.tag_configure("approved", foreground=theme.PALETTE["ok_dark"])
        elif published:
            tree.heading("seq", text=self.t("col_seq"))
            tree.column("seq", width=self.fonts["caps"].measure("N.º 0000") + self.px(12), anchor="center",
                        stretch=False)
        tree.heading("received", text=self.t("decided_at" if decisions else "col_received"), anchor="w")
        tree.heading("summary", text=self.t("col_summary"), anchor="w")
        stamp = "0000-00-00" if decisions else "00 sep 0000, 00:00"
        tree.column("received", width=self.fonts["base"].measure(stamp) + self.px(18), stretch=False)
        tree.column("summary", width=self.px(200), stretch=True)
        scroll = ttk.Scrollbar(card, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=_autohide(scroll))
        tree.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")
        empty = ttk.Label(card, style="SurfaceMuted.TLabel", wraplength=self.px(300), justify="left", padding=20)
        detail = DetailPanel(frame, self, actions=not published)
        detail.grid(row=0, column=1, sticky="nsew")
        if decisions:
            tree.bind("<<TreeviewSelect>>", self._show_decision)
        else:
            tree.bind("<<TreeviewSelect>>", lambda _e: self._on_record_select(published))
        return {"frame": frame, "tree": tree, "scroll": scroll, "empty": empty, "detail": detail}

    def _build_message(self, parent):
        frame = ttk.Frame(parent)
        frame.grid(row=0, column=0, sticky="nsew")
        card = _card(frame)
        card.pack(fill="x", anchor="n")
        inner = ttk.Frame(card, style="Surface.TFrame", padding=(26, 22, 26, 22))
        inner.pack(fill="x")
        title = ttk.Label(inner, style="SurfaceH2.TLabel")
        title.pack(anchor="w")
        body = ttk.Label(inner, style="Surface.TLabel", wraplength=self.px(640), justify="left")
        body.pack(anchor="w", pady=(8, 0))
        retry = ttk.Button(inner, text=self.t("retry"), style="Primary.TButton", command=self.retry)
        return {"frame": frame, "title": title, "body": body, "retry": retry}

    def _build_status(self):
        p = theme.PALETTE
        bar = tk.Frame(self.shell, bg=p["surface"], highlightthickness=1, highlightbackground=p["border"])
        bar.pack(side="bottom", fill="x")
        self.status_message = ttk.Label(bar, style="Status.TLabel")
        self.status_message.pack(side="left", fill="x", expand=True)
        self.status_info = ttk.Label(bar, style="Status.TLabel")
        self.status_info.pack(side="right")

    # ---------- estado y mensajes ----------
    def set_status(self, text, kind="info"):
        styles = {"info": "Status.TLabel", "ok": "StatusOk.TLabel", "warn": "StatusWarn.TLabel",
                  "error": "StatusError.TLabel"}
        self.status_message.configure(text=text, style=styles.get(kind, "Status.TLabel"))
        if self._status_after:
            self.root.after_cancel(self._status_after)
        self._status_after = self.root.after(12000, self._clear_status) if text else None

    def _clear_status(self):
        self._status_after = None
        self.status_message.configure(text="", style="Status.TLabel")

    def status_text(self):
        return self.status_message.cget("text")

    def _update_info(self):
        if self.demo:
            where = self.t("data_demo")
        else:
            path = self.location
            if len(path) > 60:
                path = path[:22] + "…" + path[-34:]
            where = self.t("data_location", path=fmt.safe_text(path))
        updated = self.t("updated_at", time=datetime.now().strftime("%H:%M:%S"))
        self.status_info.configure(text=f"{where} · {updated} · v{__version__}")

    def _error_text(self, error):
        detail = fmt.safe_text(error.detail, 220)
        if error.kind == "missing":
            return self.t("error_missing")
        if error.kind == "permission":
            return self.t("error_permission", detail=detail)
        if error.kind == "integrity":
            return self.t("error_integrity")
        return self.t("error_storage", detail=detail)

    def show_message(self, title, body, retry=False):
        view = self.message_view
        view["title"].configure(text=title)
        view["body"].configure(text=body)
        if retry:
            view["retry"].pack(anchor="w", pady=(16, 0))
        else:
            view["retry"].pack_forget()
        view["frame"].tkraise()
        self.tabs.grid_remove()

    # ---------- carga de datos ----------
    def refresh_clicked(self):
        if not self.busy:
            self.refresh()

    def retry(self):
        self.service._store = None
        self.refresh()

    def refresh(self, select=None, force=True):
        """Relee la base. Sin «force» solo redibuja lo que cambió (no molesta mientras se lee)."""
        self.last_refresh = datetime.now().timestamp()
        try:
            projects = self.service.projects()
            self.location = self.service.location
        except BackendError as error:
            self._fill_sidebar([])
            self._sidebar_signature = None
            self.project = None
            self.project_title.configure(text="")
            self.project_meta.configure(text="")
            self.show_message(self.t("error_title"), self._error_text(error), retry=True)
            return
        signature = [(item["id"], item["name"], item["pending"]) for item in projects]
        if force or signature != self._sidebar_signature:
            self._fill_sidebar(projects)
            self._sidebar_signature = signature
        self._update_info()
        if not projects:
            self.project_id = None
            self.project_title.configure(text="")
            self.project_meta.configure(text="")
            self.show_message(self.t("no_projects_title"), self.t("no_projects_body"))
            return
        ids = [item["id"] for item in projects]
        if self.project_id not in ids:
            self.project_id = next((item["id"] for item in projects if item["pending"]), ids[0])
            self.history_for = None
        if self.side_tree.selection() != (self.project_id,):
            self.syncing = True
            self.side_tree.selection_set(self.project_id)
            self.side_tree.see(self.project_id)
            if self._sync_after:
                self.root.after_cancel(self._sync_after)
            self._sync_after = self.root.after_idle(self._end_sync)
        self.load_project(select=select, force=force)

    def _end_sync(self):
        self._sync_after = None
        self.syncing = False

    def _on_destroy(self, event):
        if event.widget is not self.root:
            return
        for after in (self._tick_after, self._status_after, self._sync_after):
            if after:
                try:
                    self.root.after_cancel(after)
                except tk.TclError:
                    pass
        self._tick_after = self._status_after = self._sync_after = None

    def _fill_sidebar(self, projects):
        tree = self.side_tree
        tree.delete(*tree.get_children())
        for item in projects:
            count = item.get("pending")
            if count is None:
                text, tags = "!", ("broken",)
            else:
                text, tags = (str(count) if count else ""), (("pending",) if count else ())
            tree.insert("", "end", iid=item["id"], text="  " + fmt.safe_text(item["name"], 60),
                        values=(text,), tags=tags)

    def load_project(self, select=None, force=True):
        pid = self.project_id
        name = next((text for iid, text in self._sidebar_items() if iid == pid), "")
        try:
            project = self.service.project(pid)
            pending = self.service.pending(pid)
            counts = self.service.counts(pid)
        except BackendError as error:
            self.project = None
            self.project_title.configure(text=name)
            self.project_meta.configure(text="")
            self.show_message(self.t("error_title"), self._error_text(error), retry=False)
            return
        self.project = project
        self.project_title.configure(text=fmt.safe_text(project.get("name", "")))
        self.project_meta.configure(text="   ·   ".join([
            f"{self.t('goal')}: {fmt.safe_text(project.get('goal', ''))}",
            f"{self.t('destination')}: {fmt.safe_text(project.get('destination', ''))}",
            f"{self.t('cadence')}: {fmt.safe_text(project.get('cadence', ''))}"]))
        self.tab_buttons["pending"].configure(text=self.t("tab_pending", count=counts["pending"]))
        self.tab_buttons["history"].configure(text=self.t("tab_history", count=counts["approved"]))
        self.rejected_count.configure(text=self.t("total_rejected", count=counts["rejected"]))
        self.tabs.grid()
        ids = [row["id"] for row in pending]
        if force or pid != self._pending_for or ids != list(self.pending_rows):
            keep = select or self._selected("pending")
            self.pending_rows = {row["id"]: row for row in pending}
            self._pending_for = pid
            self._fill_records(self.pending_view, pending, published=False, keep=keep,
                               empty_text=self.t("no_pending"), pick_text=self.t("pick_pending"))
        if self.view == "history" or self.history_for == pid:
            self._load_history(keep_history=self._selected("history") if self.history_for == pid else None,
                               force=force)
        self.show_view(self.view)

    def _sidebar_items(self):
        return [(iid, self.side_tree.item(iid, "text").strip()) for iid in self.side_tree.get_children()]

    def _load_history(self, keep_history=None, force=True):
        pid = self.project_id
        rows, after = [], 0
        try:
            while True:
                page = self.service.approved(pid, after)
                rows.extend(page)
                if len(page) < 50:
                    break
                after = page[-1]["publication_seq"]
        except BackendError as error:
            self.show_message(self.t("error_title"), self._error_text(error))
            return False
        rows.sort(key=lambda row: row.get("publication_seq") or 0, reverse=True)
        if not force and pid == self.history_for and [row["id"] for row in rows] == list(self.history_rows):
            return True
        self.history_rows = {row["id"]: row for row in rows}
        self.history_for = pid
        self._fill_records(self.history_view, rows, published=True, keep=keep_history,
                           empty_text=self.t("no_history"), pick_text=self.t("pick_history"))
        return True

    def _load_decisions(self):
        view = self.decision_view
        tree = view["tree"]
        try:
            rows = self.service.decisions(self.project_id)
        except BackendError as error:
            self.show_message(self.t("error_title"), self._error_text(error))
            return False
        records = {row["id"]: row for row in rows}
        if records != self.decision_rows or not rows:
            selection = tree.selection()
            self.decision_rows = records
            tree.delete(*tree.get_children())
            for row in rows:
                status = row["status"]
                tree.insert("", "end", iid=row["id"], tags=(status,), values=(
                    self.t("state_" + status), fmt.format_timestamp(row["reviewed"], self.lang, compact=True),
                    fmt.decision_summary(self.project["fields"], row["values"], self.lang)))
            if rows:
                view["empty"].grid_remove()
                tree.grid()
                rid = selection[0] if selection and selection[0] in records else rows[0]["id"]
                tree.selection_set(rid)
                tree.see(rid)
                self._show_decision()
            else:
                tree.grid_remove()
                view["scroll"].grid_remove()
                view["empty"].configure(text=self.t("decision_empty"))
                view["empty"].grid(row=0, column=0, sticky="nw")
                view["detail"].clear("")
        return True

    def _show_decision(self, _event=None):
        view = self.decision_view
        selection = view["tree"].selection()
        if selection and selection[0] in self.decision_rows and self.project:
            view["detail"].show(self.project, self.decision_rows[selection[0]], True)

    def _fill_records(self, view, rows, published, keep, empty_text, pick_text):
        tree, project = view["tree"], self.project or {}
        fields = project.get("fields") or {}
        tree.delete(*tree.get_children())
        for row in rows:
            received = fmt.format_timestamp(row.get("created"), self.lang)
            summary = fmt.summary(fields, row.get("values") or {}, self.lang)
            values = (row.get("publication_seq"), received, summary) if published else (received, summary)
            tree.insert("", "end", iid=row["id"], values=values)
        if rows:
            view["empty"].grid_remove()
            tree.grid()
        else:
            tree.grid_remove()
            view["scroll"].grid_remove()
            view["empty"].configure(text=empty_text)
            view["empty"].grid(row=0, column=0, sticky="nw")
        if keep and tree.exists(keep):
            tree.selection_set(keep)
            tree.see(keep)
            self._show_record(published)
        else:
            view["detail"].clear(pick_text if rows else "")

    def _selected(self, which):
        tree = (self.pending_view if which == "pending" else self.history_view)["tree"]
        selection = tree.selection()
        return selection[0] if selection else None

    # ---------- interacción ----------
    def show_view(self, name):
        self.view = name
        for key, button in self.tab_buttons.items():
            button.configure(style="TabOn.TButton" if key == name else "Tab.TButton")
        if self.project is None:
            return
        if name == "decisions":
            if self._load_decisions():
                self.decision_view["frame"].tkraise()
        elif name == "history":
            if self.history_for != self.project_id and not self._load_history():
                return
            self.history_view["frame"].tkraise()
        else:
            self.pending_view["frame"].tkraise()

    def _on_project_select(self, _event=None):
        if self.syncing:
            return
        selection = self.side_tree.selection()
        if not selection or selection[0] == self.project_id:
            return
        self.project_id = selection[0]
        self.history_for = None
        self.load_project()

    def _on_record_select(self, published):
        self._show_record(published)

    def _show_record(self, published):
        rid = self._selected("history" if published else "pending")
        view = self.history_view if published else self.pending_view
        rows = self.history_rows if published else self.pending_rows
        if rid and rid in rows and self.project:
            view["detail"].show(self.project, rows[rid], published)

    def select_project(self, project_id):
        self.syncing = False
        self.side_tree.selection_set(project_id)
        self._on_project_select()

    def select_pending(self, record_id):
        self.show_view("pending")
        self.pending_view["tree"].selection_set(record_id)
        self._show_record(False)

    def select_history(self, record_id):
        self.show_view("history")
        self.history_view["tree"].selection_set(record_id)
        self._show_record(True)

    def pending_ids(self):
        return list(self.pending_view["tree"].get_children())

    def history_ids(self):
        if self.history_for != self.project_id:
            self._load_history()
        return list(self.history_view["tree"].get_children())

    def cancel_selection(self):
        tree = self.pending_view["tree"]
        tree.selection_remove(*tree.selection())
        self.pending_view["detail"].clear(self.t("pick_pending") if self.pending_rows else "")
        self.set_status(self.t("cancelled"))

    def _confirm_dialog(self, decision, project, record):
        return ConfirmDialog(self, decision, project, record).run()

    def decide(self, decision):
        rid = self._selected("pending")
        record = self.pending_rows.get(rid) if rid else None
        project = self.project
        if self.busy or self.view != "pending" or not record or not project:
            return None
        self.busy = True
        try:
            if not self.confirm(decision, project, record):
                self.set_status(self.t("cancelled"))
                return None
            order = self.pending_ids()
            position = order.index(rid) if rid in order else 0
            following = order[position + 1] if position + 1 < len(order) else (
                order[position - 1] if position > 0 else None)
            try:
                result = self.service.decide(project["id"], record["id"], decision)
            except ReviewConflict:
                self.refresh()
                self.set_status(self.t("conflict"), "warn")
                return None
            except BackendError as error:
                self.refresh()
                self.set_status(self._error_text(error), "error")
                return None
            self.history_for = None
            self.refresh(select=following)
            if result.get("status") == "approved":
                self.set_status(self.t("approved_ok", seq=result.get("publication_seq")), "ok")
            else:
                self.set_status(self.t("rejected_ok"), "ok")
            return result
        finally:
            self.busy = False

    def set_language(self, lang):
        if lang == self.lang or lang not in i18n.LANGS:
            return
        keep_pending, keep_history = self._selected("pending"), self._selected("history")
        self.lang = lang
        self.settings.save_language(lang)
        self.shell.destroy()
        self.history_for = None
        self._build()
        self.refresh(select=keep_pending)
        if keep_history and self.view == "history" and self.history_view["tree"].exists(keep_history):
            self.select_history(keep_history)

    def _on_focus(self, _event):
        """Al volver a la ventana se buscan propuestas nuevas (sin redibujar si nada cambió)."""
        if not self.busy and self.root.grab_current() is None:
            if datetime.now().timestamp() - self.last_refresh > FOCUS_REFRESH_S:
                self.refresh(force=False)

    def _tick(self):
        try:
            if not self.busy and self.root.grab_current() is None:
                self.refresh(force=False)
        finally:
            self._tick_after = self.root.after(REFRESH_MS, self._tick)


__all__ = ["App", "ConfirmDialog", "DetailPanel", "APP_NAME"]
