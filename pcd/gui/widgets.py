"""Komponen tampilan pendukung dialog parameter, tooltip, gradasi header, helper posisi jendela"""
import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
from .. import config as cfg
from ..config import BG, BORDER, CARD, HEAD_A, HEAD_B, MENU_OPTS, MUTED, PRIMARY, TEXT


def hex_rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def paint_gradient(c, w, h, a=None, b=None, step=4):
    """Gambar gradasi horizontal pada Canvas."""
    a, b = hex_rgb(a or HEAD_A), hex_rgb(b or HEAD_B)
    for x in range(0, w, step):
        t = x / max(w - 1, 1)
        c.create_rectangle(x, 0, x + step, h, outline="",
                           fill="#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)))


def center_on(win, parent, up=3):
    """Taruh jendela di tengah jendela induk."""
    win.update_idletasks()
    w, h = win.winfo_reqwidth(), win.winfo_reqheight()
    x = parent.winfo_rootx() + (parent.winfo_width() - w) // 2
    y = parent.winfo_rooty() + (parent.winfo_height() - h) // up
    win.geometry(f"+{max(x, 0)}+{max(y, 0)}")


def resolve_font(root):
    """Pakai cfg.FONT jika ada; jika tidak, cari font modern lain yang tersedia di sistem."""
    fams = set(tkfont.families(root))
    for f in (cfg.FONT, "SF Pro Text", "Helvetica Neue", "Inter", "Noto Sans", "DejaVu Sans", "Arial"):
        if f in fams: cfg.FONT = f; break
    MENU_OPTS["font"] = (cfg.FONT, 10)


class Tooltip:
    """Tooltip kecil saat kursor berhenti di atas widget."""

    def __init__(self, widget, text):
        self.w, self.text, self.tip, self.job = widget, text, None, None
        widget.bind("<Enter>", self._sched, add="+"); widget.bind("<Leave>", self._hide, add="+")
        widget.bind("<ButtonPress>", self._hide, add="+")

    def _sched(self, e=None): self._hide(); self.job = self.w.after(450, self._show)

    def _show(self):
        x, y = self.w.winfo_rootx() + 6, self.w.winfo_rooty() + self.w.winfo_height() + 6
        self.tip = tk.Toplevel(self.w); self.tip.wm_overrideredirect(True); self.tip.wm_geometry(f"+{x}+{y}")
        tk.Label(self.tip, text=self.text, bg="#1f2937", fg="white", font=(cfg.FONT, 9), padx=9, pady=4).pack()

    def _hide(self, e=None):
        if self.job: self.w.after_cancel(self.job); self.job = None
        if self.tip: self.tip.destroy(); self.tip = None


# Dialog parameter. Isinya dibuat dari daftar field: list menjadi combobox,
# angka menjadi kolom isian yang divalidasi saat OK
class ParamDialog(tk.Toplevel):
    """fields = [(key, label, default)]: list->combobox, int->bulat, float->desimal, str->teks."""

    def __init__(self, parent, title, fields):
        super().__init__(parent)
        self.withdraw()
        self.title(title); self.transient(parent); self.resizable(False, False)
        self.configure(bg=BG)
        self.result, self.vars = None, {}

        head = tk.Frame(self, bg=CARD); head.pack(fill="x")  # judul dialog
        tk.Frame(head, bg=PRIMARY, width=5).pack(side="left", fill="y")
        box = tk.Frame(head, bg=CARD); box.pack(side="left", fill="x", expand=True, padx=16, pady=12)
        tk.Label(box, text=title, bg=CARD, fg=TEXT, font=(cfg.FONT, 12, "bold")).pack(anchor="w")
        tk.Label(box, text="Atur parameter, lalu tekan OK (Enter) atau Batal (Esc)", bg=CARD, fg=MUTED,
                 font=(cfg.FONT, 9)).pack(anchor="w", pady=(2, 0))
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

        body = tk.Frame(self, bg=BG, padx=22, pady=16); body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        first = None
        for r, (key, label, d) in enumerate(fields):
            ttk.Label(body, text=label, style="Field.TLabel").grid(row=2 * r, column=0, sticky="w", pady=(0 if r == 0 else 12, 4))
            v = tk.StringVar(value=d[0] if isinstance(d, list) else str(d))
            w = (ttk.Combobox(body, textvariable=v, values=d, state="readonly", width=40) if isinstance(d, list)
                 else ttk.Entry(body, textvariable=v, width=42))
            w.grid(row=2 * r + 1, column=0, sticky="ew"); self.vars[key] = (v, d)
            if first is None: first = w

        bar = tk.Frame(self, bg=BG, padx=22); bar.pack(fill="x", pady=(0, 18))
        ttk.Button(bar, text="OK", style="Accent.TButton", command=self.ok, width=9).pack(side="right")
        ttk.Button(bar, text="Batal", command=self.destroy, width=9).pack(side="right", padx=(0, 8))
        self.bind("<Return>", lambda e: self.ok()); self.bind("<Escape>", lambda e: self.destroy())

        center_on(self, parent); self.deiconify(); self.wait_visibility()
        if first is not None:
            first.focus_set()
            if isinstance(first, ttk.Entry): first.select_range(0, "end"); first.icursor("end")
        self.grab_set(); self.wait_window()

    def ok(self):
        try:
            self.result = {k: (v.get() if isinstance(d, (list, str)) else int(float(v.get())) if isinstance(d, int)
                               else float(v.get())) for k, (v, d) in self.vars.items()}
        except ValueError:
            messagebox.showerror("Input tidak valid", "Periksa kembali isian angka.", parent=self); return
        self.destroy()
