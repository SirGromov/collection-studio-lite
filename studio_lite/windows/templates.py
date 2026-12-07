import tkinter as tk
from tkinter import ttk

from ..app_config import APP_CONFIG
from ..clipboard import enable_copy_paste
from ..constants import APP_NAME
from ..theme import apply_theme


class TemplatesWindow(tk.Toplevel):
    """Окно клишейных конструкций (patterns) с предпросмотром."""

    def __init__(self, master, patterns_dict, on_select):
        super().__init__(master)
        self.patterns_dict = patterns_dict
        self.on_select = on_select
        self.title(f"{APP_NAME} — Клише")
        self.geometry("900x500")
        self.transient(master)
        self.grab_set()
        apply_theme(self, APP_CONFIG.get("theme", "dark") == "dark")

        ttk.Label(self, text="Выберите конструкцию (двойной клик — вставить):",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=10, pady=5)

        paned = ttk.Panedwindow(self, orient="horizontal")
        paned.pack(fill="both", expand=True, padx=10, pady=5)

        left_frame = ttk.Frame(paned)
        paned.add(left_frame, weight=30)

        scroll_l = ttk.Scrollbar(left_frame)
        scroll_l.pack(side="right", fill="y")
        self.listbox = tk.Listbox(left_frame, yscrollcommand=scroll_l.set, font=("Consolas", 10))
        self.listbox.pack(side="left", fill="both", expand=True)
        scroll_l.config(command=self.listbox.yview)

        self.keys = list(self.patterns_dict.keys())
        for k in self.keys:
            self.listbox.insert("end", k)

        self.listbox.bind("<<ListboxSelect>>", self._on_select_preview)
        self.listbox.bind("<Double-Button-1>", self._do_insert)
        self.listbox.bind("<Return>", self._do_insert)

        right_frame = ttk.Frame(paned)
        paned.add(right_frame, weight=70)

        ttk.Label(right_frame, text="Предпросмотр:", font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 2))

        self.preview_text = tk.Text(right_frame, wrap="word", height=10)
        self.preview_text.pack(fill="both", expand=True)
        self.preview_text.configure(state="disabled")
        enable_copy_paste(self.preview_text)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill="x", padx=10, pady=10)
        ttk.Button(btn_frame, text="Отмена", command=self.destroy).pack(side="right")
        ttk.Button(btn_frame, text="Вставить", command=self._do_insert).pack(side="right", padx=8)

    def _on_select_preview(self, event=None):
        sel = self.listbox.curselection()
        self.preview_text.configure(state="normal")
        self.preview_text.delete("1.0", "end")
        if sel:
            key = self.keys[sel[0]]
            val = self.patterns_dict[key]
            self.preview_text.insert("1.0", f"{key}\n\n{val}")
        self.preview_text.configure(state="disabled")

    def _do_insert(self, event=None):
        sel = self.listbox.curselection()
        if not sel:
            return
        key = self.keys[sel[0]]
        val = self.patterns_dict[key]
        self.destroy()
        self.on_select(val)
