import tkinter as tk
from tkinter import ttk, messagebox

from ..app_config import APP_CONFIG, save_app_config
from ..constants import APP_NAME
from ..theme import apply_theme, set_window_icon
from .preferences import PreferencesForm


class AppSettingsWindow(tk.Toplevel):
    """Настройки программы: ник автора, ветка, тема."""

    def __init__(self, master, on_change):
        super().__init__(master)
        self.on_change = on_change
        set_window_icon(self)
        self.title(f"{APP_NAME} — Настройки программы")
        self.geometry("520x470")
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()

        ttk.Label(self, text="Настройки программы",
                  font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=20, pady=(16, 10))

        self.form = PreferencesForm(self, initial=APP_CONFIG)
        self.form.pack(fill="x", padx=20)

        btns = ttk.Frame(self)
        btns.pack(fill="x", padx=20, pady=16)
        ttk.Button(btns, text="Отмена", command=self.destroy).pack(side="right")
        ttk.Button(btns, text="Сохранить", command=self._save).pack(side="right", padx=8)

        apply_theme(self, APP_CONFIG.get("theme", "dark") == "dark")

    def _save(self):
        error = self.form.validate()
        if error:
            messagebox.showerror("Настройки", error)
            return
        APP_CONFIG.update(self.form.get_values())
        try:
            save_app_config(APP_CONFIG)
        except OSError as e:
            messagebox.showwarning("Настройки", f"Настройки применены, но не сохранены на диск:\n{e}")
        self.on_change()
        self.destroy()
