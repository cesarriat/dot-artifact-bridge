"""Ventana «Bridge Projects»: estado de cada componente y botones para conectar o desconectar apps.

Mismo estilo que Revisar propuestas. Las comprobaciones corren en segundo plano para que la
ventana no se congele. Nada se conecta sin un clic.
"""
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from revisar_propuestas import theme
from revisar_propuestas.formatting import safe_text

from . import __version__, i18n
from .center import ORDER
from .env import REPO
from revisar_propuestas.app import ASSETS
from .guide import OPTIONS, local_hint, route
from .inventory import server_health

CHIPS = {
    "connected": ("ok_soft", "ok_dark"), "previous": ("ok_soft", "ok_dark"),
    "ready": ("accent_soft", "accent"), "update": ("accent_soft", "accent"),
    "conflict": ("warn_soft", "warn"), "blocked": ("warn_soft", "warn"),
    "missing": ("chip", "muted"), "checking": ("chip", "muted"),
    "error": ("danger_soft", "danger_dark"),
}
WARN_MESSAGES = {"close_claude_desktop", "conflict_kept", "config_unreadable", "cli_failed"}


class CenterWindow:
    def __init__(self, root, center, *, lang="es", settings=None, welcome=False, sync=False):
        self.root = root
        self.center = center
        self.lang = lang if lang in i18n.LANGS else "es"
        self.settings = settings
        self.welcome = welcome
        self.sync = sync
        self.fonts = theme.apply(root)
        self.scale = max(1.0, root.winfo_fpixels("1i") / 96.0)
        self.queue = queue.Queue()
        self.snapshot = None
        self.choices = [0, 0]
        self.health = None
        self.notes = {}  # mensaje puntual por app después de una acción
        self.busy = False
        self.root.title(self.t("title"))
        width = min(int(980 * self.scale), max(root.winfo_screenwidth() - 80, 640))
        height = min(int(820 * self.scale), max(root.winfo_screenheight() - 100, 520))
        self.root.geometry(f"{width}x{height}")
        self.root.minsize(min(int(760 * self.scale), width), min(int(520 * self.scale), height))
        self.waiting = False
        self.away = False
        self._build()
        self.refresh()
        if not sync:
            self.root.bind("<FocusOut>", self._focus_out, add="+")
            self.root.bind("<FocusIn>", self._focus_in, add="+")
            self.root.after(100, self._poll)

    def _focus_out(self, event):
        # Moving between controls inside the window is not an app switch.
        self.root.after_idle(self._check_focus)

    def _check_focus(self):
        if not self.root.tk.call("focus", "-displayof", self.root._w):
            self.away = True

    def _focus_in(self, event):
        if not self.away:
            return
        self.away = False
        if self.busy:
            return
        self.busy = True
        self._run(self.center.snapshot, self._resume)

    def _resume(self, snapshot):
        if self.snapshot and not isinstance(snapshot, Exception):
            for key in ORDER:
                if self.snapshot["clients"][key] != snapshot["clients"][key]:
                    self.notes.pop(key, None)
        self._show_snapshot(snapshot)

    # ---------- utilidades ----------
    def t(self, key, **values):
        return i18n.t(self.lang, key, **values)

    def px(self, value):
        return int(round(value * self.scale))

    def _run(self, work, done):
        """Trabajo en segundo plano; el resultado vuelve a la ventana por una cola."""
        if self.sync:
            done(work())
            return

        def target():
            try:
                result = work()
            except Exception as error:  # noqa: BLE001
                result = error
            self.queue.put((done, result))
        threading.Thread(target=target, daemon=True).start()

    def _poll(self):
        try:
            while True:
                done, result = self.queue.get_nowait()
                done(result)
        except queue.Empty:
            pass
        try:
            self.root.after(100, self._poll)
        except tk.TclError:
            pass

    # ---------- construcción ----------
    def _build(self):
        p = theme.PALETTE
        self.shell = ttk.Frame(self.root)
        self.shell.pack(fill="both", expand=True)
        head = tk.Frame(self.shell, bg=p["header"], padx=self.px(20), pady=self.px(12))
        head.pack(fill="x")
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
        titles.pack(side="left", padx=(self.px(12), 0))
        tk.Label(titles, text=self.t("title"), font=self.fonts["h2"], bg=p["header"],
                 fg=p["header_text"]).pack(anchor="w")
        tk.Label(titles, text=self.t("subtitle"), font=self.fonts["small"], bg=p["header"],
                 fg=p["header_muted"]).pack(anchor="w")
        right = tk.Frame(head, bg=p["header"])
        right.pack(side="right")
        self.refresh_button = ttk.Button(right, text=self.t("refresh"), style="Head.TButton", command=self.refresh)
        self.refresh_button.pack(side="right", padx=(self.px(14), 0))
        langs = tk.Frame(right, bg=p["header"])
        langs.pack(side="right")
        tk.Label(langs, text=self.t("language"), font=self.fonts["small"], bg=p["header"],
                 fg=p["header_muted"]).pack(side="left", padx=(0, self.px(8)))
        for code in i18n.LANGS:
            ttk.Button(langs, text=code.upper(), width=3, style="HeadOn.TButton" if code == self.lang else "Head.TButton",
                       command=lambda c=code: self.set_language(c)).pack(side="left")
        bar = tk.Frame(self.shell, bg=p["surface"], highlightthickness=1, highlightbackground=p["border"])
        bar.pack(side="bottom", fill="x")
        self.status = ttk.Label(bar, style="Status.TLabel")
        self.status.pack(side="left", fill="x", expand=True)
        self.footer = ttk.Label(bar, style="Status.TLabel")
        self.footer.pack(side="right")
        holder = ttk.Frame(self.shell)
        holder.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(holder, bg=p["bg"], highlightthickness=0, bd=0)
        scroll = ttk.Scrollbar(holder, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.body = ttk.Frame(self.canvas, padding=(self.px(22), self.px(16), self.px(22), self.px(18)))
        self.body_window = self.canvas.create_window(0, 0, window=self.body, anchor="nw")
        self.body.bind("<Configure>", lambda _e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self._resize)
        self.root.bind_all("<MouseWheel>", self._wheel)
        self.root.bind_all("<Button-4>", self._wheel)
        self.root.bind_all("<Button-5>", self._wheel)
        self.wrapped = []
        self._sections()

    def _resize(self, event):
        self.canvas.itemconfigure(self.body_window, width=event.width)
        width = max(event.width - self.px(140), 300)
        for label, extra in self.wrapped:
            try:
                label.configure(wraplength=max(width - extra, 240))
            except tk.TclError:
                pass

    def _wheel(self, event):
        if getattr(event, "num", None) in (4, 5):
            step = -1 if event.num == 4 else 1
        else:
            step = -event.delta if sys.platform == "darwin" else -int(event.delta / 120) or (-1 if event.delta > 0 else 1)
        self.canvas.yview_scroll(step, "units")

    def _card(self, title):
        p = theme.PALETTE
        ttk.Label(self.body, text=title, style="Caps.TLabel").pack(anchor="w", pady=(self.px(10), self.px(6)))
        card = tk.Frame(self.body, bg=p["surface"], highlightthickness=1, highlightbackground=p["border"])
        card.pack(fill="x")
        inner = ttk.Frame(card, style="Surface.TFrame", padding=(self.px(18), self.px(6), self.px(18), self.px(10)))
        inner.pack(fill="x")
        return inner

    def _text(self, parent, style="Surface.TLabel", extra=0, **pack):
        label = ttk.Label(parent, style=style, justify="left", wraplength=self.px(640))
        label.pack(anchor="w", fill="x", **pack)
        self.wrapped.append((label, extra))
        return label

    def _chip(self, parent):
        return tk.Label(parent, font=self.fonts["caps"], padx=self.px(8), pady=self.px(2))

    def _set_chip(self, chip, state):
        p = theme.PALETTE
        bg, fg = CHIPS.get(state, CHIPS["missing"])
        chip.configure(text=self.t(f"state_{state}"), bg=p[bg], fg=p[fg])

    def _guide(self, event=None):
        self.choices = [combo.current() for combo in self.inputs]
        count = self.snapshot["projects"]["projects"] if self.snapshot else None
        states = ({k: v.state for k, v in self.snapshot["clients"].items()}
                  if self.snapshot else None)
        title, step, self.prompt = route(count, *self.choices, self.lang, states)
        self.local_hint.configure(text=local_hint(states, self.lang))
        self.hint.configure(text=f"{title} · {step}")
        self.copy_button.configure(text="Copiar para ChatGPT, Dot o Claude" if self.lang == "es"
                                   else "Copy for ChatGPT, Dot or Claude")

    def _copy_guide(self):
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.prompt)
        except tk.TclError:
            messagebox.showinfo("Bridge Projects", self.prompt, parent=self.root)
            return
        self.copy_button.configure(text="Copiado · Pegalo en tu chat" if self.lang == "es"
                                   else "Copied · Paste in your chat")

    def _sections(self):
        p = theme.PALETTE
        es = self.lang == "es"
        guide = self._card("SEGUÍ EN TU CHAT" if es else "STAY IN YOUR CHAT")
        self._text(guide, style="SurfaceMuted.TLabel").configure(
            text="Dot y Artifact son opcionales. La conexión a Claude Desktop es local."
            if es else "Dot and Artifact are optional. The Claude Desktop connection is local.")
        self.claude_button = ttk.Button(guide, style="Primary.TButton", command=self._claude_click)
        self.claude_status = self._text(guide, style="SurfaceMuted.TLabel")
        controls = ttk.Frame(guide, style="Surface.TFrame")
        controls.pack(fill="x", pady=self.px(6))
        self.inputs = []
        for index, name in enumerate(("Dot", "Artifact")):
            ttk.Label(controls, text=name, style="Field.TLabel").grid(row=0, column=index*2, padx=(0, 6))
            combo = ttk.Combobox(controls, state="readonly", values=OPTIONS[self.lang], width=14)
            combo.current(self.choices[index])
            combo.grid(row=0, column=index*2+1, sticky="ew", padx=(0, self.px(14)))
            controls.columnconfigure(index*2+1, weight=1)
            combo.bind("<<ComboboxSelected>>", self._guide)
            self.inputs.append(combo)
        self.hint = self._text(guide)
        self.copy_button = ttk.Button(guide, style="Primary.TButton", command=self._copy_guide)
        # Keep the optional prompt internally. MCP reports status directly.
        self.local_hint = self._text(guide, style="SurfaceMuted.TLabel", pady=(self.px(5), 0))
        self._guide()
        pc = self._card(self.t("section_pc"))
        self.rows = {}
        for key, title in (("server", self.t("server")), ("projects", self.t("projects")),
                           ("previous", self.t("previous"))):
            row = ttk.Frame(pc, style="Surface.TFrame")
            row.pack(fill="x", pady=(self.px(8), self.px(2)))
            top = ttk.Frame(row, style="Surface.TFrame")
            top.pack(fill="x")
            ttk.Label(top, text=title, style="Field.TLabel").pack(side="left")
            button = None
            if key == "projects":
                button = ttk.Button(top, text=self.t("open_review"), style="Ghost.TButton", command=self.open_review)
                button.pack(side="right")
            detail = ttk.Frame(row, style="Surface.TFrame")
            detail.pack(fill="x", pady=(self.px(2), self.px(4)))
            self.rows[key] = {"detail": detail, "button": button}
            tk.Frame(row, height=1, bg=p["border"]).pack(fill="x", pady=(self.px(6), 0))
        apps = self._card(self.t("section_apps"))
        top = ttk.Frame(apps, style="Surface.TFrame")
        top.pack(fill="x", pady=(self.px(6), 0))
        self.connect_all = ttk.Button(top, text=self.t("connect_all"), style="Primary.TButton",
                                      command=self.connect_ready)
        self.apps = {}
        for key in ORDER:
            row = ttk.Frame(apps, style="Surface.TFrame")
            row.pack(fill="x", pady=(self.px(8), 0))
            head = ttk.Frame(row, style="Surface.TFrame")
            head.pack(fill="x")
            ttk.Label(head, text=self.t(key), style="Field.TLabel").pack(side="left")
            chip = self._chip(head)
            chip.pack(side="left", padx=(self.px(10), 0))
            button = ttk.Button(head, style="Primary.TButton")
            message = self._text(row, pady=(self.px(4), 0))
            note = self._text(row, style="StatusWarn.TLabel", pady=(self.px(4), 0))
            note.pack_forget()
            scope = self._text(row, style="SurfaceMuted.TLabel", pady=(self.px(2), 0))
            scope.configure(text=self.t(f"scope_{key}"))
            tk.Frame(row, height=1, bg=p["border"]).pack(fill="x", pady=(self.px(8), 0))
            self.apps[key] = {"chip": chip, "button": button, "message": message, "note": note, "scope": scope}
        scope = self._card(self.t("section_scope"))
        self._text(scope, pady=(self.px(6), self.px(4))).configure(text=self.t("scope_body"))
        skill = self._card(self.t("skill").upper())
        line = ttk.Frame(skill, style="Surface.TFrame")
        line.pack(fill="x", pady=(self.px(6), self.px(4)))
        ttk.Button(line, text=self.t("show_skill"), style="Ghost.TButton", command=self.show_skill).pack(side="right")
        self._text(line, extra=self.px(160)).configure(text=self.t("skill_body"))

    # ---------- pintar el estado ----------
    def refresh(self):
        if self.busy:
            return
        self.busy = True
        self.status.configure(text=self.t("busy"), style="Status.TLabel")
        for widgets in self.apps.values():
            self._set_chip(widgets["chip"], "checking")
            widgets["button"].pack_forget()
        self._run(lambda: self.center.snapshot(), self._show_snapshot)
        self.health = None
        self._show_health(None)
        self._run(lambda: server_health(self.center.env), self._show_health)

    def _show_snapshot(self, snapshot):
        self.busy = False
        if isinstance(snapshot, Exception):
            self.snapshot = None
            self._guide()
            self.status.configure(text=safe_text(f"{type(snapshot).__name__}: {snapshot}", 200),
                                  style="StatusError.TLabel")
            return
        self.snapshot = snapshot
        self.status.configure(text="", style="Status.TLabel")
        self._render()

    def _render(self):
        snapshot = self.snapshot
        if not snapshot:
            return
        self._guide()
        self._claude_state()
        self._render_projects(snapshot["projects"])
        self._render_previous(snapshot["previous"])
        ready = False
        for key in ORDER:
            status = snapshot["clients"][key]
            widgets = self.apps[key]
            self._set_chip(widgets["chip"], status.state)
            widgets["message"].configure(text=self.t(status.message, **status.params))
            button = widgets["button"]
            button.pack_forget()
            if status.action == "connect":
                button.configure(text=self.t("update" if status.state == "update" else "connect"),
                                 style="Primary.TButton", command=lambda k=key: self.act(k, "connect"))
                button.pack(side="right")
                ready = True
            elif status.action == "disconnect":
                button.configure(text=self.t("disconnect"), style="Ghost.TButton",
                                 command=lambda k=key: self.act(k, "disconnect"))
                button.pack(side="right")
            note = self.notes.get(key)
            if note:
                widgets["note"].configure(text=note)
                widgets["note"].pack(anchor="w", fill="x", pady=(self.px(4), 0), before=widgets["scope"])
            else:
                widgets["note"].pack_forget()
        if ready:
            self.connect_all.pack(side="right")
        else:
            self.connect_all.pack_forget()
        path = snapshot["projects"].get("path", "")
        if len(path) > 58:
            path = path[:20] + "…" + path[-36:]
        self.footer.configure(text=self.t("footer", path=safe_text(path), version=__version__))

    def _claude_state(self):
        es = self.lang == "es"
        status = self.snapshot["clients"]["claude_desktop"]
        self.claude_button.pack_forget()
        if status.state in ("ready", "update"):
            if self.waiting:
                label = "Cancelar espera" if es else "Cancel wait"
                line = ("Salí de Claude desde el ícono del reloj. Dejá Bridge abierto. Se conectará al cerrar Claude."
                        if es else "Quit Claude from the system tray. Leave Bridge open to connect when Claude exits.")
            else:
                label = "Conectar Claude Desktop" if es else "Connect Claude Desktop"
                line = ("Podés seguir en Claude. Si está abierto, Bridge esperará a que salgas."
                        if es else "Stay in Claude. If it is running, Bridge will wait for you to quit.")
            self.claude_button.configure(text=label)
            self.claude_button.pack(anchor="w", before=self.claude_status, pady=self.px(4))
        else:
            self.waiting = False
            line = ""
            if status.state == "connected":
                line = ("Claude Desktop configurado. Abrí Claude y preguntá «¿Cómo está Bridge?». "
                        "Puede consultar el estado local sin capturas. El acceso del Dot y el Artifact sigue sin confirmar."
                        if es else "Claude Desktop configured. Open Claude and ask “How is Bridge?”. "
                        "Local status needs no screenshots. Dot and Artifact access is still unverified.")
        self.claude_status.configure(text=line)

    def _claude_click(self):
        if self.waiting:
            self.waiting = False
            self._claude_state()
        elif not self.busy and self.snapshot:
            self.act("claude_desktop", "connect")

    def _retry_claude(self):
        if not self.waiting or not self.snapshot:
            return
        if self.busy:
            self.root.after(1500, self._retry_claude)
            return
        self.busy = True
        client = self.center.clients["claude_desktop"]
        self._run(lambda: (client.status(), client.running()), self._claude_checked)

    def _claude_checked(self, result):
        self.busy = False
        if not self.waiting or not self.snapshot:
            return
        if isinstance(result, Exception):
            self.waiting = False
            self.refresh()
            return
        status, running = result
        if status.state not in ("ready", "update"):
            self.waiting = False
            self.refresh()
        elif running:
            self.root.after(3000, self._retry_claude)
        else:
            self.waiting = False
            self.act("claude_desktop", "connect")

    def _clear(self, frame):
        for child in frame.winfo_children():
            child.destroy()

    def _render_projects(self, summary):
        detail = self.rows["projects"]["detail"]
        self._clear(detail)
        if summary.get("error"):
            text = self.t("projects_error", error=safe_text(summary["error"], 160))
        elif not summary.get("exists") or not summary.get("projects"):
            text = self.t("projects_none")
        else:
            text = self.t("projects_count", projects=self._count("w_project", summary["projects"]),
                          pending=self._count("w_pending", summary["pending"]))
        self._text(detail, style="SurfaceMuted.TLabel").configure(text=text)

    def _count(self, key, n):
        return self.t(f"{key}_1") if n == 1 else self.t(f"{key}_n", n=n)

    def _render_previous(self, items):
        detail = self.rows["previous"]["detail"]
        self._clear(detail)
        if not items:
            self._text(detail, style="SurfaceMuted.TLabel").configure(text=self.t("prev_none"))
            return
        for item in items:
            params = {k: safe_text(v, 120) for k, v in item.params.items()}
            style = "StatusWarn.TLabel" if item.kind == "warning" else "SurfaceMuted.TLabel"
            self._text(detail, style=style, pady=(0, self.px(2))).configure(text="• " + self.t(item.key, **params))

    def _show_health(self, health):
        self.health = health
        detail = self.rows["server"]["detail"]
        self._clear(detail)
        if health is None:
            text, style = self.t("server_checking"), "SurfaceMuted.TLabel"
        elif isinstance(health, Exception) or not health.get("ok"):
            error = health if isinstance(health, Exception) else health.get("error") or health.get("tools")
            text, style = self.t("server_bad", error=safe_text(error, 200)), "StatusError.TLabel"
        else:
            text, style = self.t("server_ok", count=len(health["tools"])), "StatusOk.TLabel"
        self._text(detail, style=style).configure(text=text)

    # ---------- acciones ----------
    def act(self, key, action):
        if self.busy:
            return
        if action == "disconnect" and not self.sync:
            if not messagebox.askokcancel(self.t("title"), self.t("confirm_disconnect", app=self.t(key)),
                                          parent=self.root):
                return
        self.busy = True
        self.status.configure(text=self.t("busy"), style="Status.TLabel")
        self._run(lambda: (self.center.act(key, action), self.center.client_statuses()),
                  lambda result: self._after_action(key, result))

    def _after_action(self, key, result):
        self.busy = False
        if isinstance(result, Exception):
            self.status.configure(text=safe_text(f"{type(result).__name__}: {result}", 200), style="StatusError.TLabel")
            return
        (_status, message, params), statuses = result
        params = {k: safe_text(v, 300) for k, v in (params or {}).items()}
        if key == "claude_desktop" and message == "close_claude_desktop" and not self.waiting:
            self.waiting = True
            self.root.after(3000, self._retry_claude)
        if message:
            text = self.t(message, app=self.t(key), **params)
            self.notes[key] = text
            self.status.configure(text=text, style="StatusWarn.TLabel" if message in WARN_MESSAGES else "StatusOk.TLabel")
        else:
            self.notes.pop(key, None)
        if self.snapshot:
            self.snapshot["clients"] = statuses  # Codex y ChatGPT comparten configuración
        self._render()

    def connect_ready(self):
        if self.busy:
            return
        self.busy = True
        self.status.configure(text=self.t("busy"), style="Status.TLabel")
        self._run(lambda: (self.center.connect_ready(), self.center.client_statuses()), self._after_connect_ready)

    def _after_connect_ready(self, result):
        self.busy = False
        if isinstance(result, Exception):
            self.status.configure(text=safe_text(str(result), 200), style="StatusError.TLabel")
            return
        outcomes, statuses = result
        for key, (_status, message, params) in outcomes.items():
            if message:
                self.notes[key] = self.t(message, app=self.t(key), **{k: safe_text(v, 300) for k, v in params.items()})
        if self.snapshot:
            self.snapshot["clients"] = statuses
        self.status.configure(text="", style="Status.TLabel")
        self._render()

    def open_review(self):
        command = self.center.env.review_command()
        cwd = None if self.center.env.install_dir else str(REPO / "review-ui")
        flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        try:
            subprocess.Popen(command, cwd=cwd, creationflags=flags, close_fds=True)
        except OSError as error:
            self.status.configure(text=safe_text(str(error), 200), style="StatusError.TLabel")

    def show_skill(self):
        path = self.center.env.skill_zip
        if os.name == "nt":
            subprocess.Popen(["explorer", f"/select,{path}"])
        else:
            self.status.configure(text=safe_text(str(path)), style="Status.TLabel")

    def set_language(self, lang):
        if lang == self.lang or lang not in i18n.LANGS:
            return
        self.lang = lang
        if self.settings:
            self.settings.save_language(lang)
        self.notes = {}  # los avisos estaban en el otro idioma
        self.shell.destroy()
        self.root.title(self.t("title"))
        self._build()
        self._show_health(self.health)
        self._render()
