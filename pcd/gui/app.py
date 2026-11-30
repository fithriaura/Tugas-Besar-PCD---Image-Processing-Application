"""Class utama aplikasi : menu, tampilan, alur run/apply/undo, file, About."""
import os
import sys
import webbrowser
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import numpy as np
from PIL import Image, ImageTk
from .. import config as cfg
from ..config import (
    APP_NAME, BG, BORDER, BTN, BTN_HOVER, BTN_PRESS, CANVAS, CARD, FAINT, FT,
    GITHUB_URL, MENU_OPTS, MUTED, PRIMARY, PRIMARY_DARK, PRIMARY_SOFT, SMOOTH,
    STATUS_BG, TEAM_MEMBERS, TEXT, YOUTUBE_URL,
)
from ..utils import Cancel
from ..operations import hist_eq
from .widgets import ParamDialog, Tooltip, center_on, paint_gradient, resolve_font
from .menu_spec import build_menu_spec


class ImageProcessingApp:
    """Jendela utama"""

    def __init__(self, root):
        self.root = root
        resolve_font(root)
        self.scale = max(1.0, root.winfo_fpixels("1i") / 96)  # skala layar (DPI tinggi)
        self.root.title(APP_NAME)
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        w, h = min(int(980 * self.scale), sw - 60), min(int(660 * self.scale), sh - 100)
        self.root.geometry(f"{w}x{h}+{(sw - w) // 2}+{max((sh - h) // 3, 0)}")
        self.root.minsize(min(int(720 * self.scale), w), min(int(520 * self.scale), h))
        self.original = self.current = self.filepath = self.save_path = None
        self.history, self.last_op, self._photos = [], "-", []
        self._hover, self._job, self.cards = False, None, []
        self.root.configure(bg=BG); self.setup_style()
        self.build_menu(); self.build_ui()
        self.root.bind("<Control-o>", lambda e: self.open_file())
        self.root.bind("<Control-s>", lambda e: self.save_file())
        self.root.bind("<Control-z>", lambda e: self.undo())

    # Struktur menu sebagai tabel di pcd/gui/menu_spec.py
    def menu_spec(self):
        return build_menu_spec(self)

    # Membangun menu bar dari tabel menu_spec()
    def build_menu(self):
        accel = {"Open...": "Ctrl+O", "Save": "Ctrl+S"}  

        def fill(menu, items):
            for it in items:
                if it is None: menu.add_separator(); continue
                label, spec = it
                if isinstance(spec, list):
                    sub = tk.Menu(menu, **MENU_OPTS); menu.add_cascade(label=label, menu=sub); fill(sub, spec)
                elif isinstance(spec, tuple): menu.add_command(label=label, command=lambda l=label, s=spec: self.run(l, *s))
                elif spec == "disabled": menu.add_command(label=label, state="disabled")
                else: menu.add_command(label=label, command=spec, accelerator=accel.get(label, ""))
        mb = tk.Menu(self.root, **(MENU_OPTS if sys.platform != "win32" else {}))
        self.root.config(menu=mb); fill(mb, self.menu_spec())

    def setup_style(self):
        st = ttk.Style(); st.theme_use("clam")
        st.configure(".", font=(cfg.FONT, 10), background=BG, foreground=TEXT)
        st.configure("Bar.TFrame", background=CARD)
        st.configure("Card.TLabel", background=CARD, foreground=TEXT, font=(cfg.FONT, 11, "bold"))
        st.configure("Muted.TLabel", background=CARD, foreground=MUTED, font=(cfg.FONT, 9))
        st.configure("Field.TLabel", background=BG, foreground=TEXT, font=(cfg.FONT, 9))
        st.configure("Status.TLabel", background=STATUS_BG, foreground=MUTED, font=(cfg.FONT, 9), padding=(14, 6))

        def button(name, base, hover, press, fg, border, disabled_bg, disabled_fg):
            st.configure(name, padding=(16, 7), relief="flat", borderwidth=1, background=base, foreground=fg,
                         bordercolor=border, lightcolor=base, darkcolor=base, focuscolor=base, focusthickness=0)
            st.map(name, background=[("disabled", disabled_bg), ("pressed", press), ("active", hover)],
                   lightcolor=[("disabled", disabled_bg), ("pressed", press), ("active", hover)],
                   darkcolor=[("disabled", disabled_bg), ("pressed", press), ("active", hover)],
                   bordercolor=[("disabled", BORDER), ("pressed", press), ("active", hover)],
                   foreground=[("disabled", disabled_fg)])
        button("TButton", BTN, BTN_HOVER, BTN_PRESS, TEXT, BORDER, BTN, FAINT)
        button("Accent.TButton", PRIMARY, PRIMARY_DARK, "#17458f", "white", PRIMARY, "#9db9f2", "white")

        for n in ("TEntry", "TCombobox"):
            st.configure(n, padding=(8, 6), fieldbackground="white", foreground=TEXT, insertcolor=TEXT,
                         bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER)
            st.map(n, bordercolor=[("focus", PRIMARY)], lightcolor=[("focus", PRIMARY)], darkcolor=[("focus", PRIMARY)])
        st.configure("TCombobox", arrowsize=16, arrowcolor=MUTED, background=BTN)
        st.map("TCombobox", fieldbackground=[("readonly", "white")], foreground=[("readonly", TEXT)],
               selectbackground=[("readonly", "white")], selectforeground=[("readonly", TEXT)],
               background=[("active", BTN_HOVER)])
        self.root.option_add("*TCombobox*Listbox.font", (cfg.FONT, 10))
        self.root.option_add("*TCombobox*Listbox.background", "white")
        self.root.option_add("*TCombobox*Listbox.selectBackground", PRIMARY)
        self.root.option_add("*TCombobox*Listbox.selectForeground", "white")

    # Susunan layar header, toolbar, status bar, dan dua panel citra
    def build_ui(self):
        s = self.scale
        self.header = tk.Canvas(self.root, height=int(68 * s), highlightthickness=0, bd=0)
        self.header.pack(fill="x"); self.header.bind("<Configure>", self.draw_header)

        bar = ttk.Frame(self.root, style="Bar.TFrame", padding=(14, 9)); bar.pack(fill="x")

        def tbtn(text, cmd, tip, style="TButton", **pk):
            b = ttk.Button(bar, text=text, style=style, command=cmd); b.pack(side="left", **pk); Tooltip(b, tip); return b
        tbtn("Open", self.open_file, "Buka citra  (Ctrl+O)", "Accent.TButton", padx=(0, 6))
        tbtn("Save", self.save_file, "Simpan citra hasil  (Ctrl+S)", padx=3)
        tk.Frame(bar, bg=BORDER, width=1, height=int(24 * s)).pack(side="left", padx=14)
        self.btn_undo = tbtn("Undo", self.undo, "Batalkan operasi terakhir  (Ctrl+Z)", padx=3)
        self.btn_reset = tbtn("Reset ke Asli", self.reset, "Kembalikan hasil ke citra asli", padx=3)
        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x")

        sb = tk.Frame(self.root, bg=STATUS_BG); sb.pack(fill="x", side="bottom")  # status bar
        tk.Frame(sb, bg=BORDER, height=1).pack(fill="x", side="top")
        self.status = tk.StringVar(value="Siap. Buka citra lewat File > Open... atau klik panel kiri.")
        self.status_r = tk.StringVar(value="")
        ttk.Label(sb, textvariable=self.status_r, style="Status.TLabel").pack(side="right")
        ttk.Label(sb, textvariable=self.status, style="Status.TLabel", anchor="w").pack(side="left", fill="x", expand=True)

        main = ttk.Frame(self.root, padding=(14, 12, 14, 14)); main.pack(fill="both", expand=True)
        main.columnconfigure((0, 1), weight=1, uniform="p"); main.rowconfigure(0, weight=1)
        self.canvases, self.info, self.cards = [], [], []
        for col, title in enumerate(["Citra Asli", "Citra Hasil"]):
            card = tk.Frame(main, bg=CARD, highlightbackground=BORDER, highlightcolor=BORDER, highlightthickness=1)
            card.grid(row=0, column=col, sticky="nsew", padx=(0, 8) if col == 0 else (8, 0))
            top = tk.Frame(card, bg=CARD); top.pack(fill="x", padx=14, pady=(12, 8))
            ttk.Label(top, text=title, style="Card.TLabel").pack(side="left")
            pill = tk.Label(top, bg=PRIMARY_SOFT, fg=PRIMARY_DARK, font=(cfg.FONT, 8), padx=9, pady=2)  # label ukuran dan mode citra
            cv = tk.Canvas(card, bg=CANVAS, highlightthickness=0); cv.pack(fill="both", expand=True, padx=12, pady=(0, 12))
            cv.bind("<Configure>", lambda e: self.schedule_refresh())
            self.canvases.append(cv); self.info.append(pill); self.cards.append(card)
        cv0 = self.canvases[0]
        cv0.bind("<Button-1>", lambda e: self.original is None and self.open_file())
        cv0.bind("<Enter>", lambda e: self._set_hover(True)); cv0.bind("<Leave>", lambda e: self._set_hover(False))
        self.update_buttons()

    def draw_header(self, e=None):
        c, s = self.header, self.scale
        c.delete("all"); w, h = max(c.winfo_width(), 1), max(c.winfo_height(), 1)
        paint_gradient(c, w, h)
        cx, cy, r, g = int(38 * s), h // 2, int(19 * s), int(5 * s)
        c.create_oval(cx - r, cy - r, cx + r, cy + r, fill="white", outline="")  # logo sederhana
        c.create_arc(cx - r + g, cy - r + g, cx + r - g, cy + r - g, start=90, extent=180, fill=PRIMARY_DARK, outline="")
        c.create_oval(cx - r + g, cy - r + g, cx + r - g, cy + r - g, outline=PRIMARY_DARK, width=2)
        c.create_text(int(70 * s), cy - int(11 * s), anchor="w", text=APP_NAME, fill="white", font=(cfg.FONT, 15, "bold"))
        c.create_text(int(70 * s), cy + int(13 * s), anchor="w", fill="#c9dcff", font=(cfg.FONT, 9),
                      text="Gunakan menu di bagian atas untuk memilih operasi")

    def set_info(self, k, text):
        lab = self.info[k]
        if text: lab.config(text=text); lab.pack(side="right")
        else: lab.pack_forget()

    def _set_hover(self, v):
        if self._hover != v and self.original is None: self._hover = v; self.refresh()

    def schedule_refresh(self):
        """Tunda gambar ulang agar resize jendela tetap mulus."""
        if self._job: self.root.after_cancel(self._job)
        self._job = self.root.after(25, self.refresh)

    @staticmethod
    def _icon(cv, cx, cy, col, plus):
        if plus:
            cv.create_oval(cx - 26, cy - 26, cx + 26, cy + 26, outline=col, width=2)
            cv.create_line(cx - 11, cy, cx + 11, cy, fill=col, width=3, capstyle="round")
            cv.create_line(cx, cy - 11, cx, cy + 11, fill=col, width=3, capstyle="round")
        else:
            cv.create_rectangle(cx - 26, cy - 18, cx + 26, cy + 18, outline=col, width=2)
            cv.create_oval(cx - 15, cy - 11, cx - 7, cy - 3, outline=col, width=2)
            cv.create_polygon(cx - 22, cy + 14, cx - 6, cy - 2, cx + 2, cy + 6, cx + 10, cy - 4, cx + 22, cy + 14,
                              outline=col, fill="", width=2)

    # Menggambar ulang kedua panel citra beserta label ukuran dan mode
    def refresh(self):
        self._job = None; self._photos = []
        hints = ["Klik di sini atau File > Open...", "Hasil operasi akan tampil di sini"]
        subs = ["PNG, JPG, BMP, TIFF, GIF, WEBP", "Pilih operasi dari menu di atas"]
        for k, (img, cv) in enumerate(zip((self.original, self.current), self.canvases)):
            cv.delete("all"); w, h = max(cv.winfo_width(), 20), max(cv.winfo_height(), 20)
            cv.config(cursor="hand2" if (k == 0 and img is None) else "")
            if img is None:
                self.set_info(k, "")
                hot = (k == 0 and self._hover); col = PRIMARY if hot else FAINT
                cv.create_rectangle(16, 16, w - 16, h - 16, outline=col, dash=(6, 5), fill=PRIMARY_SOFT if hot else "")
                self._icon(cv, w // 2, h // 2 - 30, col, plus=(k == 0))
                cv.create_text(w // 2, h // 2 + 22, text=hints[k], fill=PRIMARY_DARK if hot else MUTED, font=(cfg.FONT, 10, "bold"))
                cv.create_text(w // 2, h // 2 + 44, text=subs[k], fill=FAINT, font=(cfg.FONT, 9)); continue
            s = max(min((w - 32) / img.width, (h - 32) / img.height, 1.0), 0.01)
            dw, dh = max(1, int(img.width * s)), max(1, int(img.height * s))
            zoom = f"  \u2022  tampil {int(s * 100)}%" if s < 1 else ""
            self.set_info(k, f"{img.width} x {img.height} px  \u2022  {img.mode}{zoom}")
            ph = ImageTk.PhotoImage(img.resize((dw, dh), SMOOTH)); self._photos.append(ph)
            x0, y0 = (w - dw) // 2, (h - dh) // 2
            cv.create_rectangle(x0 + 3, y0 + 4, x0 + dw + 3, y0 + dh + 4, fill="#d3d9e7", outline="")  # bayangan
            cv.create_rectangle(x0 - 1, y0 - 1, x0 + dw, y0 + dh, outline=BORDER, fill="white")
            cv.create_image(x0, y0, image=ph, anchor="nw")
        self.update_buttons()

    # Status bar nama file dan operasi terakhir
    def set_status(self):
        self.status.set(f"{os.path.basename(self.filepath or '-')}   \u2022   operasi terakhir: {self.last_op}")
        self.status_r.set(f"riwayat undo: {len(self.history)}")

    def update_buttons(self):
        self.btn_undo.state(["!disabled" if self.history else "disabled"])
        self.btn_reset.state(["!disabled" if self.original is not None else "disabled"])

    def flash(self, k):
        """Kedipan singkat pada tepi panel sebagai umpan balik bahwa hasil sudah diperbarui."""
        card = self.cards[k]; card.config(highlightbackground=PRIMARY, highlightcolor=PRIMARY)
        self.root.after(500, lambda: card.config(highlightbackground=BORDER, highlightcolor=BORDER))

    def need(self):
        if self.current is None: messagebox.showwarning("Belum ada citra", "Buka citra dulu lewat File > Open...")
        return self.current is not None

    # Alur run() menampilkan dialog parameter bila perlu, lalu apply() menjalankan fungsi,
    # menyimpan riwayat undo, dan memperbarui tampilan
    def run(self, name, fields, func):
        """Tampilkan dialog parameter (jika ada) lalu jalankan func(citra, **parameter)."""
        if not self.need(): return
        kw = {}
        if fields:
            kw = ParamDialog(self.root, name, fields(self.current) if callable(fields) else fields).result
            if kw is None: return
        self.apply(name, lambda i: func(i, **kw))

    # Operasi dikerjakan pada hasil terakhir, jadi bisa ditumpuk
    def apply(self, name, func):
        if not self.need(): return False
        self.status.set(f"Memproses: {name} ...")
        self.root.config(cursor="watch"); self.root.update_idletasks()
        try:
            result = func(self.current)
        except Cancel:
            self.set_status(); return False
        except Exception as ex:
            self.set_status(); messagebox.showerror(f"Error - {name}", str(ex)); return False
        finally:
            self.root.config(cursor="")
        self.history.append(self.current); del self.history[:-20]
        self.current, self.last_op = result, name
        self.refresh(); self.set_status(); self.flash(1); return True

    def undo(self):
        if self.history: self.current, self.last_op = self.history.pop(), "Undo"; self.refresh(); self.set_status()

    def reset(self):
        if self.original is not None:
            self.history.append(self.current); self.current, self.last_op = self.original.copy(), "Reset"
            self.refresh(); self.set_status()

    # Citra hitam putih dibuka sebagai mode L selain itu sebagai RGB
    def open_file(self):
        p = filedialog.askopenfilename(title="Buka citra", filetypes=FT)
        if not p: return
        try:
            img = Image.open(p); img = img.convert("L") if img.mode in ("L", "1") else img.convert("RGB")
        except Exception as ex:
            messagebox.showerror("Gagal membuka", str(ex)); return
        self.original, self.current, self.filepath = img, img.copy(), p
        self.history, self.save_path, self.last_op = [], None, "Open"
        self.refresh(); self.set_status()

    # Jika belum ada nama file dilanjutkan ke Save As
    def save_file(self):
        if not self.need(): return
        if self.save_path: self.current.save(self.save_path); self.status.set(f"Tersimpan: {self.save_path}")
        else: self.save_as()

    def save_as(self):
        if not self.need(): return
        p = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("BMP", "*.bmp"), ("TIFF", "*.tif")])
        if p:
            try: self.current.save(p); self.save_path = p; self.status.set(f"Tersimpan: {p}")
            except Exception as ex: messagebox.showerror("Gagal menyimpan", str(ex))

    # Setelah equalization tampilkan histogram sebelum dan sesudah
    def m_hist_eq(self):
        if not self.apply("Histogram Equalization", hist_eq): return
        win = tk.Toplevel(self.root); win.title("Histogram - sebelum & sesudah equalization")
        win.configure(bg=BG, padx=16, pady=16); win.transient(self.root); win.resizable(False, False)
        win.bind("<Escape>", lambda e: win.destroy())
        cw, ch = int(300 * self.scale), int(190 * self.scale)
        for col, (title, im, color) in enumerate((("Sebelum", self.history[-1], "#8a97b1"), ("Sesudah", self.current, PRIMARY))):
            h = np.bincount(np.asarray(im.convert("L")).ravel(), minlength=256)
            card = tk.Frame(win, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
            card.grid(row=0, column=col, padx=(0, 10) if col == 0 else 0)
            tk.Label(card, text=title, bg=CARD, fg=TEXT, font=(cfg.FONT, 10, "bold")).pack(anchor="w", padx=12, pady=(10, 2))
            c = tk.Canvas(card, width=cw, height=ch, bg=CARD, highlightthickness=0); c.pack(padx=10, pady=(0, 10))
            L, base, top = 10, ch - 24, 12
            pw, bw = cw - 2 * L, max(1, int((cw - 2 * L) / 256 + 0.99))
            for i, v in enumerate(h):
                x = L + i * pw / 255
                c.create_line(x, base, x, base - (base - top) * v / max(h.max(), 1), fill=color, width=bw)
            c.create_line(L, base + 1, L + pw, base + 1, fill=BORDER)
            for val, anc in ((0, "w"), (128, "center"), (255, "e")):
                c.create_text(L + val * pw / 255, base + 12, text=str(val), anchor=anc, fill=MUTED, font=(cfg.FONT, 8))
        center_on(win, self.root, up=2)

    def show_about(self):
        win = tk.Toplevel(self.root); win.withdraw()
        win.title("Info Tim Developer"); win.transient(self.root); win.resizable(False, False); win.configure(bg=CARD)
        win.bind("<Escape>", lambda e: win.destroy())
        s = self.scale; bw, bh = int(420 * s), int(86 * s)
        ban = tk.Canvas(win, width=bw, height=bh, highlightthickness=0, bd=0); ban.pack()
        paint_gradient(ban, bw, bh)
        ban.create_text(int(22 * s), bh // 2 - int(11 * s), anchor="w", text=APP_NAME, fill="white", font=(cfg.FONT, 14, "bold"))
        body = tk.Frame(win, bg=CARD, padx=24, pady=16); body.pack(fill="x")
        tk.Label(body, text="PEMBUAT", bg=CARD, fg=MUTED, font=(cfg.FONT, 8, "bold")).pack(anchor="w")
        for n, nim in TEAM_MEMBERS:
            row = tk.Frame(body, bg=CARD); row.pack(fill="x", pady=3)
            tk.Label(row, text=f"\u2022  {n}", bg=CARD, fg=TEXT, font=(cfg.FONT, 10)).pack(side="left")
            tk.Label(row, text=nim, bg=PRIMARY_SOFT, fg=PRIMARY_DARK, font=(cfg.FONT, 8), padx=8, pady=1).pack(side="right")
        tk.Frame(body, bg=BORDER, height=1).pack(fill="x", pady=(12, 10))
        tk.Label(body, text="MATA KULIAH", bg=CARD, fg=MUTED, font=(cfg.FONT, 8, "bold")).pack(anchor="w")
        tk.Label(body, text="Pengolahan Citra Digital", bg=CARD, fg=TEXT, font=(cfg.FONT, 10)).pack(anchor="w", pady=(2, 0))
        bar = tk.Frame(win, bg=CARD, padx=24); bar.pack(fill="x", pady=(0, 18))
        ttk.Button(bar, text="Tutup", style="Accent.TButton", command=win.destroy).pack(side="right")
        ttk.Button(bar, text="YouTube", command=lambda: webbrowser.open(YOUTUBE_URL)).pack(side="right", padx=(0, 8))
        ttk.Button(bar, text="GitHub", command=lambda: webbrowser.open(GITHUB_URL)).pack(side="right", padx=(0, 8))
        center_on(win, self.root); win.deiconify(); win.wait_visibility(); win.grab_set(); win.wait_window()
