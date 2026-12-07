import tkinter as tk
from tkinter import ttk, messagebox

from ..app_config import APP_CONFIG
from ..constants import APP_NAME
from ..theme import apply_theme, set_window_icon


class EffectWindow(tk.Toplevel):
    """Окно вставки эффектов."""

    def __init__(self, master, effects_dict, on_ready):
        super().__init__(master)
        self.effects_dict = effects_dict
        self.on_ready = on_ready
        set_window_icon(self)
        self.title(f"{APP_NAME} — Эффект")
        self.geometry("400x280")
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()
        apply_theme(self, APP_CONFIG.get("theme", "dark") == "dark")

        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ttk.Label(frame, text="Эффект:").grid(row=0, column=0, sticky="w", pady=5)
        self.effect_var = tk.StringVar()
        effect_keys = sorted(self.effects_dict.keys())
        self.effect_combo = ttk.Combobox(frame, textvariable=self.effect_var, values=effect_keys)
        self.effect_combo.grid(row=0, column=1, sticky="ew", padx=5)

        ttk.Label(frame, text="Минуты:").grid(row=1, column=0, sticky="w", pady=5)
        self.min_var = tk.StringVar(value="0")
        ttk.Entry(frame, textvariable=self.min_var, width=10).grid(row=1, column=1, sticky="w", padx=5)

        ttk.Label(frame, text="Секунды:").grid(row=2, column=0, sticky="w", pady=5)
        self.sec_var = tk.StringVar(value="0")
        ttk.Entry(frame, textvariable=self.sec_var, width=10).grid(row=2, column=1, sticky="w", padx=5)

        ttk.Label(frame, text="Сила:").grid(row=3, column=0, sticky="w", pady=5)
        self.lvl_var = tk.StringVar(value="1")
        ttk.Entry(frame, textvariable=self.lvl_var, width=10).grid(row=3, column=1, sticky="w", padx=5)

        frame.columnconfigure(1, weight=1)

        btns = ttk.Frame(self)
        btns.pack(fill="x", padx=20, pady=10)
        ttk.Button(btns, text="Отмена", command=self.destroy).pack(side="right")
        ttk.Button(btns, text="Готово", command=self._do_insert).pack(side="right", padx=8)

    def _do_insert(self):
        effect_ru = self.effect_var.get().strip()
        if not effect_ru:
            messagebox.showerror("Ошибка", "Выберите эффект.")
            return
        try:
            mins = int(self.min_var.get())
            secs = int(self.sec_var.get())
            lvl = int(self.lvl_var.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Минуты, секунды и сила должны быть числами.")
            return
        if len(str(secs)) == 1:
            secs = "0" + str(secs)
        text = f"{effect_ru}|{mins}:{secs}|{lvl}"
        self.destroy()
        self.on_ready(text)
