import tkinter as tk
from tkinter import ttk

from ..app_config import APP_CONFIG
from ..clipboard import enable_copy_paste
from ..constants import APP_NAME
from ..theme import apply_theme, set_window_icon


class BossWindow(tk.Toplevel):
    """Окно вставки параметров босса."""

    def __init__(self, master, mobs_dict, drop_splitter, on_ready):
        super().__init__(master)
        self.mobs_dict = mobs_dict
        self.drop_splitter = drop_splitter
        self.on_ready = on_ready
        set_window_icon(self)
        self.title(f"{APP_NAME} — Параметры босса")
        self.geometry("700x600")
        self.transient(master)
        self.grab_set()
        apply_theme(self, APP_CONFIG.get("theme", "dark") == "dark")

        canvas = tk.Canvas(self, borderwidth=0, highlightthickness=0)
        scroll = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        inner = ttk.Frame(canvas)
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        win = canvas.create_window((0, 0), window=inner, anchor="nw")

        def _cfg(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfigure(win, width=canvas.winfo_width())

        inner.bind("<Configure>", _cfg)
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(win, width=canvas.winfo_width()))

        main_frame = ttk.LabelFrame(inner, text="Основные параметры")
        main_frame.pack(fill="x", padx=10, pady=5)

        self.vars = {}
        ttk.Label(main_frame, text="Монстр:").grid(row=0, column=0, sticky="w", padx=5, pady=3)
        self.vars["monster"] = tk.StringVar()
        mob_keys = sorted(self.mobs_dict.keys())
        ttk.Combobox(main_frame, textvariable=self.vars["monster"], values=mob_keys).grid(
            row=0, column=1, sticky="ew", padx=5, pady=3)

        ttk.Label(main_frame, text="ХП:").grid(row=1, column=0, sticky="w", padx=5, pady=3)
        self.vars["hp"] = tk.StringVar()
        e_hp = ttk.Entry(main_frame, textvariable=self.vars["hp"])
        e_hp.grid(row=1, column=1, sticky="ew", padx=5, pady=3)
        enable_copy_paste(e_hp)

        ttk.Label(main_frame, text="Атака:").grid(row=2, column=0, sticky="w", padx=5, pady=3)
        self.vars["atk"] = tk.StringVar()
        e_atk = ttk.Entry(main_frame, textvariable=self.vars["atk"])
        e_atk.grid(row=2, column=1, sticky="ew", padx=5, pady=3)
        enable_copy_paste(e_atk)

        ttk.Label(main_frame, text="Имя:").grid(row=3, column=0, sticky="w", padx=5, pady=3)
        self.vars["name"] = tk.StringVar()
        e_name = ttk.Entry(main_frame, textvariable=self.vars["name"])
        e_name.grid(row=3, column=1, sticky="ew", padx=5, pady=3)
        enable_copy_paste(e_name)

        main_frame.columnconfigure(1, weight=1)

        equip_frame = ttk.LabelFrame(inner, text="Снаряжение (ID дропа и шанс)")
        equip_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(equip_frame, text="Слот", font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w", padx=5, pady=3)
        ttk.Label(equip_frame, text="ID дропа", font=("Segoe UI", 9, "bold")).grid(row=0, column=1, sticky="w", padx=5, pady=3)
        ttk.Label(equip_frame, text="Шанс", font=("Segoe UI", 9, "bold")).grid(row=0, column=2, sticky="w", padx=5, pady=3)

        equip_slots = [
            ("main", "Главная рука"),
            ("off", "Вторая рука"),
            ("head", "Шлем"),
            ("chest", "Нагрудник"),
            ("legs", "Поножи"),
            ("feet", "Ботинки"),
        ]

        for i, (key, label) in enumerate(equip_slots, start=1):
            ttk.Label(equip_frame, text=label + ":").grid(row=i, column=0, sticky="w", padx=5, pady=3)

            self.vars[f"{key}_id"] = tk.StringVar()
            e_id = ttk.Entry(equip_frame, textvariable=self.vars[f"{key}_id"])
            e_id.grid(row=i, column=1, sticky="ew", padx=5, pady=3)
            enable_copy_paste(e_id)

            self.vars[f"{key}_chance"] = tk.StringVar()
            e_ch = ttk.Entry(equip_frame, textvariable=self.vars[f"{key}_chance"], width=10)
            e_ch.grid(row=i, column=2, sticky="w", padx=5, pady=3)
            enable_copy_paste(e_ch)

        equip_frame.columnconfigure(1, weight=1)

        btns = ttk.Frame(inner)
        btns.pack(fill="x", padx=10, pady=10)
        ttk.Button(btns, text="Отмена", command=self.destroy).pack(side="right")
        ttk.Button(btns, text="Готово", command=self._do_insert).pack(side="right", padx=8)

    def _do_insert(self):
        lines = ["босс"]
        mob = self.vars["monster"].get().strip()
        if mob:
            lines.append(f"монстр: {mob}")
        hp = self.vars["hp"].get().strip()
        if hp:
            lines.append(f"хп: {hp}")
        atk = self.vars["atk"].get().strip()
        if atk:
            lines.append(f"атака: {atk}")
        name = self.vars["name"].get().strip()
        if name:
            lines.append(f"имя: {name}")

        equip_slots = [
            ("main", "главная рука"),
            ("off", "вторая рука"),
            ("head", "шлем"),
            ("chest", "нагрудник"),
            ("legs", "поножи"),
            ("feet", "ботинки"),
        ]

        for key, label in equip_slots:
            drop_id = self.vars[f"{key}_id"].get().strip()
            chance = self.vars[f"{key}_chance"].get().strip()
            if drop_id:
                if chance:
                    lines.append(f"{label}: {drop_id}{self.drop_splitter}{chance}")
                else:
                    lines.append(f"{label}: {drop_id}")

        text = "\n".join(lines)
        self.destroy()
        self.on_ready(text)
