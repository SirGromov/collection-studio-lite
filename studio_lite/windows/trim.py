import tkinter as tk
from tkinter import ttk, messagebox

from ..app_config import APP_CONFIG
from ..constants import APP_NAME
from ..theme import apply_theme, set_window_icon


class TrimWindow(tk.Toplevel):
    """Окно вставки отделки."""

    def __init__(self, master, trims_dict, on_ready):
        super().__init__(master)
        self.on_ready = on_ready
        set_window_icon(self)
        self.title(f"{APP_NAME} — Отделка")
        self.geometry("400x220")
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()
        apply_theme(self, APP_CONFIG.get("theme", "dark") == "dark")

        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ttk.Label(frame, text="Шаблон:").grid(row=0, column=0, sticky="w", pady=5)
        self.pattern_var = tk.StringVar()
        all_keys = sorted(trims_dict.keys())
        ttk.Combobox(frame, textvariable=self.pattern_var, values=all_keys).grid(row=0, column=1, sticky="ew", padx=5)

        ttk.Label(frame, text="Материал:").grid(row=1, column=0, sticky="w", pady=5)
        self.mat_var = tk.StringVar()
        ttk.Combobox(frame, textvariable=self.mat_var, values=all_keys).grid(row=1, column=1, sticky="ew", padx=5)

        frame.columnconfigure(1, weight=1)

        btns = ttk.Frame(self)
        btns.pack(fill="x", padx=20, pady=10)
        ttk.Button(btns, text="Отмена", command=self.destroy).pack(side="right")
        ttk.Button(btns, text="Готово", command=self._do_insert).pack(side="right", padx=8)

    def _do_insert(self):
        pat = self.pattern_var.get().strip()
        mat = self.mat_var.get().strip()
        if not pat or not mat:
            messagebox.showerror("Ошибка", "Выберите и шаблон, и материал.")
            return
        text = f"Отделка|{pat}|{mat}"
        self.destroy()
        self.on_ready(text)
