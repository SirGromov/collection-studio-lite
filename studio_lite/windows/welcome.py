import tkinter as tk
from tkinter import ttk, messagebox

from ..app_config import APP_CONFIG, save_app_config
from ..constants import APP_NAME
from ..storage import create_project_if_missing
from ..theme import apply_theme, set_window_icon
from .preferences import PreferencesForm


class WelcomeWindow(tk.Tk):
    """Приветствие при первом запуске: ник автора, ветка и тема."""

    def __init__(self):
        super().__init__()
        set_window_icon(self)
        self.title(f"{APP_NAME} — Добро пожаловать")
        self.geometry("560x520")
        self.resizable(False, False)
        self.completed = False

        ttk.Label(self, text="Добро пожаловать!", font=("Segoe UI", 18, "bold")).pack(pady=(20, 4))
        ttk.Label(self, foreground="#888888", justify="center",
                  text="Несколько настроек перед началом работы.\n"
                       "Позже их можно изменить в настройках программы.").pack(pady=(0, 14))

        self.form = PreferencesForm(
            self,
            initial={"nickname": "", "branch": APP_CONFIG.get("branch", "skyblock"),
                     "theme": APP_CONFIG.get("theme", "dark")},
            on_theme_change=self._preview_theme)
        self.form.pack(fill="x", padx=24)

        btns = ttk.Frame(self)
        btns.pack(fill="x", padx=24, pady=20)
        ttk.Button(btns, text="Начать работу", command=self._finish).pack(side="right")

        self._preview_theme(APP_CONFIG.get("theme", "dark"))
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.form.nick_entry.focus_set()

    def _preview_theme(self, theme: str):
        dark = theme == "dark"
        apply_theme(self, dark)
        self.configure(bg="#2b2b2b" if dark else "#f0f0f0")  # в светлой теме apply_theme фон окна не меняет

    def _finish(self):
        error = self.form.validate()
        if error:
            messagebox.showerror("Настройки", error)
            return
        APP_CONFIG.update(self.form.get_values())
        APP_CONFIG["configured"] = True
        try:
            save_app_config(APP_CONFIG)
            create_project_if_missing()  # единственный проект создаётся при первом запуске
        except OSError as e:
            APP_CONFIG["configured"] = False
            messagebox.showerror("Ошибка", f"Не удалось сохранить настройки или создать проект:\n{e}")
            return
        self.completed = True
        self.destroy()
