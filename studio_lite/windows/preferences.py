import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

from ..clipboard import enable_copy_paste
from ..form import BRANCHES

_BRANCH_HINTS = {
    "skyblock": "отдельные чары и атрибуты для 1.12 и 1.16",
    "survival": "один набор чар и атрибутов",
}


class PreferencesForm(ttk.Frame):
    """Ник автора, ветка и тема — общая часть приветственного окна и настроек программы."""

    def __init__(self, master, initial: dict, on_theme_change: Optional[Callable[[str], None]] = None):
        super().__init__(master)
        self.nick_var = tk.StringVar(value=initial.get("nickname", ""))
        self.branch_var = tk.StringVar(value=initial.get("branch", "skyblock"))
        self.theme_var = tk.StringVar(value=initial.get("theme", "dark"))

        nick_box = ttk.LabelFrame(self, text="Ник автора")
        nick_box.pack(fill="x", pady=(0, 10))
        self.nick_entry = ttk.Entry(nick_box, textvariable=self.nick_var)
        self.nick_entry.pack(fill="x", padx=10, pady=(10, 4))
        enable_copy_paste(self.nick_entry)
        ttk.Label(nick_box, text="Подставляется в поле «Автор» формы.",
                  foreground="#888888").pack(anchor="w", padx=10, pady=(0, 10))

        branch_box = ttk.LabelFrame(self, text="Ветка")
        branch_box.pack(fill="x", pady=(0, 10))
        for branch in BRANCHES.values():
            ttk.Radiobutton(branch_box, text=f"{branch.title} — {_BRANCH_HINTS.get(branch.key, '')}",
                            variable=self.branch_var, value=branch.key).pack(anchor="w", padx=10, pady=4)

        theme_box = ttk.LabelFrame(self, text="Тема программы")
        theme_box.pack(fill="x")
        command = (lambda: on_theme_change(self.theme_var.get())) if on_theme_change else None
        ttk.Radiobutton(theme_box, text="Тёмная", variable=self.theme_var, value="dark",
                        command=command).pack(anchor="w", padx=10, pady=4)
        ttk.Radiobutton(theme_box, text="Светлая", variable=self.theme_var, value="light",
                        command=command).pack(anchor="w", padx=10, pady=4)

    def get_values(self) -> dict:
        return {"nickname": self.nick_var.get().strip(),
                "branch": self.branch_var.get(),
                "theme": self.theme_var.get()}

    def validate(self) -> Optional[str]:
        values = self.get_values()
        if not values["nickname"]:
            return "Укажите ник автора."
        if values["branch"] not in BRANCHES:
            return "Выберите ветку."
        return None
