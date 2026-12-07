import json
import tkinter as tk
import webbrowser
from tkinter import ttk, messagebox
from typing import Optional

from ..app_config import APP_CONFIG, get_branch
from ..clipboard import enable_copy_paste
from ..config_manager import ConfigManager, find_config_root
from ..constants import APP_NAME, AUTOSAVE_INTERVAL_MS, FORM_URL_WARN_LENGTH, RARITIES
from ..form import BRANCHES, build_form_url
from ..models import ProjectItem
from ..storage import load_or_create_project, save_project
from ..theme import apply_theme, set_window_icon
from .app_settings import AppSettingsWindow
from .boss import BossWindow
from .effect import EffectWindow
from .templates import TemplatesWindow
from .trim import TrimWindow


class EditorWindow(tk.Tk):
    """Редактор предметов единственного проекта с отправкой в Google-форму."""

    def __init__(self):
        super().__init__()
        set_window_icon(self)
        self.title(APP_NAME)
        self.geometry("1200x780")
        self.protocol("WM_DELETE_WINDOW", self._close)

        try:
            self.state('zoomed')
        except tk.TclError:
            try:
                self.attributes('-zoomed', True)
            except tk.TclError:
                self.attributes('-fullscreen', True)

        self.fields = {}
        self.current_uid: Optional[str] = None
        self._is_updating = False
        self._baseline: Optional[ProjectItem] = None  # состояние предмета при открытии (для отката)
        self._last_saved: Optional[str] = None

        self.branch = get_branch()
        self.cfg = ConfigManager(find_config_root())
        mode_loaded = self.cfg.load_for_mode(BRANCHES[self.branch].mode)
        self.project, load_warning = load_or_create_project()
        self.startup_warnings = self._collect_startup_warnings(load_warning, mode_loaded)

        self._build_menu()
        self.bind("<Control-s>", lambda e: self.save_now())

        paned = ttk.Panedwindow(self, orient="horizontal")
        paned.pack(fill="both", expand=True)

        left = ttk.Frame(paned)
        paned.add(left, weight=15)

        ttk.Label(left, text="Предметы по редкостям",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=6, pady=(6, 2))

        self.tree = ttk.Treeview(left, show="tree", selectmode="browse")
        self.tree.pack(fill="both", expand=True, padx=6, pady=6)
        # Используем ButtonRelease и KeyRelease для перехвата ДО смены выделения
        self.tree.bind("<ButtonRelease-1>", self._on_tree_click)
        self.tree.bind("<KeyRelease-Up>", self._on_tree_click)
        self.tree.bind("<KeyRelease-Down>", self._on_tree_click)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        left_btns = ttk.Frame(left)
        left_btns.pack(fill="x", padx=6, pady=(0, 6))
        ttk.Button(left_btns, text="+ Создать", command=self.add_item).pack(side="left")
        ttk.Button(left_btns, text="− Удалить", command=self.delete_item).pack(side="left", padx=4)

        self.right = ttk.Frame(paned)
        paned.add(self.right, weight=85)
        self._build_editor(self.right)

        # Привязка горячих клавиш для окон помощи (независимо от раскладки)
        self.bind("<Alt-KeyPress>", self._on_alt_key)

        status = ttk.Frame(self)
        status.pack(fill="x", side="bottom")
        self.status_var = tk.StringVar(value="Готово")
        ttk.Label(status, textvariable=self.status_var,
                  relief="sunken", anchor="w").pack(side="left", fill="x", expand=True)
        ttk.Button(status, text="Отправить форму ►", command=self.send_form).pack(side="right", padx=4, pady=4)
        ttk.Button(status, text="Сохранить", command=self.save_now).pack(side="right", padx=4, pady=4)

        self._refresh_tree()
        if self.project.items:
            self._select_item(self.project.items[0].uid)
        self._last_saved = self._dump_project()

        self._apply_app_theme()
        self.after(300, self._show_startup_warnings)
        self.after(AUTOSAVE_INTERVAL_MS, self._autosave_tick)

    # ------------------------------------------------------------------
    # Меню, запуск, тема
    # ------------------------------------------------------------------
    def _build_menu(self):
        menubar = tk.Menu(self)

        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="Сохранить", command=self.save_now, accelerator="Ctrl+S")
        filemenu.add_command(label="Отправить форму…", command=self.send_form)
        menubar.add_cascade(label="Файл", menu=filemenu)

        extra_menu = tk.Menu(menubar, tearoff=0)
        extra_menu.add_command(label="Вставить клише (Alt+A)", command=self._open_cliche)
        extra_menu.add_command(label="Вставить эффект (Alt+E)", command=self._open_effect)
        extra_menu.add_command(label="Вставить параметры босса (Alt+M)", command=self._open_boss)
        extra_menu.add_command(label="Вставить отделку (Alt+T)", command=self._open_trim)
        menubar.add_cascade(label="Дополнительно", menu=extra_menu)

        progmenu = tk.Menu(menubar, tearoff=0)
        progmenu.add_command(label="Настройки программы…", command=self.open_settings)
        progmenu.add_separator()
        progmenu.add_command(label="Выход", command=self._close)
        menubar.add_cascade(label="Программа", menu=progmenu)

        self.config(menu=menubar)

    def _collect_startup_warnings(self, load_warning, mode_loaded):
        warnings = []
        if load_warning:
            warnings.append(load_warning)
        if self.cfg.errors:
            warnings.append("Предупреждения при загрузке конфигов:\n" + "\n".join(self.cfg.errors[:5]))
        if not mode_loaded and self.cfg.modes:
            warnings.append(f"В конфигах нет режима «{BRANCHES[self.branch].mode}» — подсказки по предметам, "
                            f"эффектам, мобам и отделкам недоступны.")
        return warnings

    def _show_startup_warnings(self):
        if self.startup_warnings:
            messagebox.showwarning("Предупреждения", "\n\n".join(self.startup_warnings))
            self.startup_warnings = []

    def _apply_app_theme(self):
        dark = APP_CONFIG.get("theme", "dark") == "dark"
        apply_theme(self, dark)
        self.configure(bg="#2b2b2b" if dark else "#f0f0f0")

    def open_settings(self):
        AppSettingsWindow(self, on_change=self._on_settings_changed)

    def _on_settings_changed(self):
        """Ник, ветка или тема изменены: перестраиваем редактор под новую ветку."""
        if self.current_uid:
            self.apply_current(silent=True)  # сохранить правки под прежней раскладкой полей
        new_branch = get_branch()
        if new_branch != self.branch:
            self.branch = new_branch
            self.cfg.load_for_mode(BRANCHES[new_branch].mode)
            for child in self.right.winfo_children():
                child.destroy()
            self.fields = {}
            self._build_editor(self.right)
        self._apply_app_theme()
        if self.current_uid:
            self._load_item(self.current_uid)
        self._persist()
        self.status_var.set(f"Настройки обновлены: ветка {BRANCHES[self.branch].title}")

    # ------------------------------------------------------------------
    # Горячие клавиши
    # ------------------------------------------------------------------
    def _on_alt_key(self, event):
        kc = event.keycode
        is_shift = bool(event.state & 0x0001)
        if kc == 65:  # A
            self._open_cliche()
            return "break"
        elif kc == 69:  # E
            self._open_effect()
            return "break"
        elif kc == 77:  # M
            self._open_boss()
            return "break"
        elif kc == 78:  # N
            if is_shift:
                self._navigate_item(-1)  # Alt+Shift+N
            else:
                self._navigate_item(1)  # Alt+N
            return "break"
        elif kc == 84:  # T
            self._open_trim()
            return "break"
        elif 49 <= kc <= 55:  # Цифры 1-6
            if is_shift:
                triggers = {
                    49: "Когда в ведущей руке:",
                    50: "Когда во второй руке:",
                    51: "Когда надето на голову:",
                    52: "Когда надето:",
                    53: "Когда надето на ноги:",
                    54: "Когда обуто:"
                }
                text = triggers.get(kc)
            else:
                stats_triggers = {
                    49: "Урон",
                    50: "Скорость атаки",
                    51: "Броня",
                    52: "Твёрдость брони",
                    53: "Здоровье",
                    54: "Скорость",
                    55: "Удача"
                }
                text = stats_triggers.get(kc)

            if text:
                self._insert_trigger(text)
            return "break"

    # ------------------------------------------------------------------
    # Поля редактора (по описанию формы выбранной ветки)
    # ------------------------------------------------------------------
    def _build_editor(self, parent):
        canvas = tk.Canvas(parent, borderwidth=0, highlightthickness=0)
        scroll = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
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

        item_types = self.cfg.get_item_types()
        specs = list(BRANCHES[self.branch].fields)
        i = 0
        while i < len(specs):
            spec = specs[i]
            if spec.row:
                group = [spec]
                j = i + 1
                while j < len(specs) and specs[j].row == spec.row:
                    group.append(specs[j])
                    j += 1
                row = ttk.Frame(inner)
                row.pack(fill="x", padx=10, pady=6)
                for col_idx, s in enumerate(group):
                    col = ttk.Frame(row)
                    col.grid(row=0, column=col_idx, sticky="nsew", padx=(0 if col_idx == 0 else 10, 0))
                    row.columnconfigure(col_idx, weight=s.weight)
                    self._add_field(col, s, item_types)
                i = j
            else:
                box = ttk.Frame(inner)
                box.pack(fill="x", padx=10, pady=6)
                self._add_field(box, spec, item_types)
                i += 1

        apply_row = ttk.Frame(inner)
        apply_row.pack(fill="x", padx=10, pady=10)
        ttk.Button(apply_row, text="Откатить изменения",
                   command=self.rollback_current).pack(side="right")

    def _add_field(self, container, spec, item_types):
        ttk.Label(container, text=spec.label, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 2))

        if spec.widget == "text":
            t = tk.Text(container, height=spec.height, wrap="word")
            t.pack(fill="x", expand=True)
            enable_copy_paste(t)
            self.fields[spec.key] = t
        elif spec.widget == "entry":
            v = tk.StringVar()
            e = ttk.Entry(container, textvariable=v)
            e.pack(fill="x", expand=True)
            enable_copy_paste(e)
            self.fields[spec.key] = v
        elif spec.widget == "combo":
            v = tk.StringVar()
            c = ttk.Combobox(container, textvariable=v, values=RARITIES, state="readonly")
            c.pack(fill="x", expand=True)
            self.fields[spec.key] = v
        elif spec.widget == "combo_entry":
            v = tk.StringVar()
            c = ttk.Combobox(container, textvariable=v, values=item_types)
            c.pack(fill="x", expand=True)
            self.fields[spec.key] = v

            def on_key(e, cb=c, vv=v, vals=item_types):
                typed = vv.get().lower()
                if typed:
                    cb["values"] = [x for x in vals if typed in x.lower()]
                else:
                    cb["values"] = vals

            c.bind("<KeyRelease>", on_key)
        elif spec.widget == "author":
            # ник берётся из настроек программы, в предмете не хранится
            v = tk.StringVar(value=APP_CONFIG.get("nickname", ""))
            ttk.Entry(container, textvariable=v, state="readonly").pack(fill="x", expand=True)
            self.fields[spec.key] = v

    def _set_field(self, key, value):
        w = self.fields.get(key)
        if w is None:
            return
        if isinstance(w, tk.Text):
            w.delete("1.0", "end")
            w.insert("1.0", value or "")
        else:
            w.set(value or "")

    def _get_field(self, key):
        w = self.fields.get(key)
        if w is None:
            return ""
        if isinstance(w, tk.Text):
            return w.get("1.0", "end-1c")
        return w.get()

    def _item_field_keys(self):
        """Поля предмета, которые есть в форме текущей ветки (автор в предмете не хранится)."""
        return [f.key for f in BRANCHES[self.branch].fields if f.key != "author"]

    # ------------------------------------------------------------------
    # Дерево предметов
    # ------------------------------------------------------------------
    def _refresh_tree(self):
        opened = set()
        for iid in self.tree.get_children(""):
            if self.tree.item(iid, "open"):
                opened.add(iid)
        self.tree.delete(*self.tree.get_children(""))

        by_rarity = {r: [] for r in RARITIES}
        for idx, item in enumerate(self.project.items):
            r = item.rarity if item.rarity in RARITIES else "Обычная"
            by_rarity[r].append((idx, item))

        for r in RARITIES:
            items = by_rarity[r]
            label = f"{r} ({len(items)})"
            node = self.tree.insert("", "end", text=label, open=(r in opened or True))
            for idx, item in items:
                self.tree.insert(node, "end", iid=item.uid, text=f"№{idx + 1}  {item.name}")

    def _on_tree_click(self, event):
        if self._is_updating:
            return

        # Получаем элемент, на который кликнули (или который выделен стрелками)
        sel = self.tree.selection()
        if not sel:
            return
        new_uid = sel[0]

        # Если кликнули на категорию (не предмет) или на текущий предмет — ничего не делаем
        if not self.tree.exists(new_uid) or new_uid == self.current_uid:
            return

        if not any(x.uid == new_uid for x in self.project.items):
            return

        # Сначала сохраняем ТЕКУЩИЙ предмет (до переключения)
        if self.current_uid:
            self.apply_current(silent=True)
            self._persist(only_if_changed=True)

        # Теперь загружаем новый
        self._is_updating = True
        try:
            self._load_item(new_uid)
        finally:
            self._is_updating = False

    def _on_select(self, event):
        pass

    def _navigate_item(self, direction):
        """Переключает текущий предмет на следующий (1) или предыдущий (-1)
        по визуальному порядку в дереве."""
        if not self.project.items:
            return

        # Собираем все uid предметов в том порядке, в котором они видны в TreeView
        tree_uids = []
        for cat_node in self.tree.get_children(""):
            for item_node in self.tree.get_children(cat_node):
                tree_uids.append(item_node)

        if not tree_uids:
            return

        if not self.current_uid or self.current_uid not in tree_uids:
            # Если ничего не выбрано, выбираем первый
            self._select_item(tree_uids[0])
            return

        current_visual_idx = tree_uids.index(self.current_uid)
        new_visual_idx = current_visual_idx + direction

        if 0 <= new_visual_idx < len(tree_uids):
            self._select_item(tree_uids[new_visual_idx])

    def _select_item(self, uid):
        if not self.tree.exists(uid):
            return

        if self._is_updating:
            self.tree.selection_set(uid)
            self.tree.see(uid)
            return

        # Сохраняем текущий перед программным переключением
        if self.current_uid and self.current_uid != uid:
            self.apply_current(silent=True)
            self._persist(only_if_changed=True)

        self._is_updating = True
        try:
            self.tree.selection_set(uid)
            self.tree.see(uid)
            self._load_item(uid)
        finally:
            self._is_updating = False

    # ------------------------------------------------------------------
    # Предмет: загрузка, применение, добавление, удаление, откат
    # ------------------------------------------------------------------
    def _get_current_index(self):
        if not self.current_uid:
            return -1
        return next((i for i, x in enumerate(self.project.items) if x.uid == self.current_uid), -1)

    def _load_item(self, uid):
        self.current_uid = uid
        idx = self._get_current_index()
        if idx == -1:
            return

        item = self.project.items[idx]
        for key in self._item_field_keys():
            self._set_field(key, getattr(item, key, ""))
        self._set_field("author", APP_CONFIG.get("nickname", ""))
        self._baseline = ProjectItem.from_dict(item.to_dict())

        self.status_var.set(f"Редактируется: #{idx + 1} {item.name}")

    def _match_item_type(self, typed):
        for valid_key in self.cfg.items_bukkit.keys():
            if valid_key.lower() == typed.lower():
                return valid_key
        return None

    def apply_current(self, silent=False):
        if self._is_updating:
            return
        idx = self._get_current_index()
        if idx == -1:
            return
        item = self.project.items[idx]

        type_error = None
        if "item_type" in self.fields:
            typed = self._get_field("item_type").strip()
            if self.cfg.items_bukkit:
                matched = self._match_item_type(typed)
                if matched:
                    item.item_type = matched
                else:
                    item.item_type = typed  # правки остальных полей не теряем
                    type_error = f"Предмет «{typed}» не найден в items_bukkit.yml"
            else:
                item.item_type = typed

        old_rarity = item.rarity
        for key in self._item_field_keys():
            if key == "item_type":
                continue
            value = self._get_field(key)
            if key == "name":
                value = value.strip() or "Без имени"
            elif key == "rarity":
                value = value or "Обычная"
            setattr(item, key, value)

        # Обновляем текст узла в дереве
        try:
            if self.tree.exists(self.current_uid):
                self.tree.item(self.current_uid, text=f"№{idx + 1}  {item.name}")
        except Exception:
            pass

        # Если редкость изменилась — перестраиваем дерево
        if old_rarity != item.rarity:
            self._is_updating = True
            try:
                self._refresh_tree()
                if self.tree.exists(self.current_uid):
                    self.tree.selection_set(self.current_uid)
                    self.tree.see(self.current_uid)
            finally:
                self._is_updating = False

        if type_error and not silent:
            messagebox.showerror("Ошибка", type_error)
        elif not silent:
            self.status_var.set(f"Применено: #{idx + 1} {item.name}")

    def _default_type(self):
        types = self.cfg.get_item_types()
        if not types:
            return "камень"
        return next((t for t in types if t.lower() == "камень"), types[0])

    def add_item(self):
        new_item = ProjectItem(item_type=self._default_type())
        self.project.items.append(new_item)
        self._refresh_tree()
        self._select_item(new_item.uid)
        self._persist()

    def delete_item(self):
        idx = self._get_current_index()
        if idx == -1:
            return
        if not messagebox.askyesno("Удалить", "Удалить выбранный предмет?"):
            return

        del self.project.items[idx]
        self.current_uid = None
        if not self.project.items:  # в проекте всегда остаётся хотя бы один предмет
            self.project.items.append(ProjectItem(item_type=self._default_type()))
        self._refresh_tree()

        first = next((c for g in self.tree.get_children("") for c in self.tree.get_children(g)), None)
        if first:
            self._select_item(first)
        self._persist()

    def rollback_current(self):
        idx = self._get_current_index()
        saved = self._baseline
        if idx == -1 or saved is None or saved.uid != self.current_uid:
            messagebox.showinfo("Откат", "Сохранённая версия предмета не найдена.")
            return

        if not messagebox.askyesno("Откат",
                                   f"Откатить изменения в предмете «{saved.name}» до момента открытия?"):
            return

        self.project.items[idx] = ProjectItem.from_dict(saved.to_dict())

        self._is_updating = True
        try:
            self._refresh_tree()
            if self.tree.exists(self.current_uid):
                self.tree.selection_set(self.current_uid)
                self.tree.see(self.current_uid)
        finally:
            self._is_updating = False
        self._load_item(self.current_uid)
        self.status_var.set(f"Изменения откачены: {saved.name}")

    # ------------------------------------------------------------------
    # Подстановщики
    # ------------------------------------------------------------------
    def _get_active_text_widget(self):
        """Возвращает текущий текстовый виджет, в котором стоит каретка."""
        widget = self.focus_get()
        if isinstance(widget, tk.Text):
            return widget
        return None

    def _open_cliche(self):
        patterns = self.cfg.patterns.get("attributes", {}) if self.cfg.patterns else {}
        if not patterns:
            messagebox.showinfo("Клише", "Конфиг клише пуст или не загружен.")
            return
        TemplatesWindow(self, patterns, on_select=self._copy_to_clipboard)

    def _open_effect(self):
        effects = self.cfg.effects
        if not effects:
            messagebox.showinfo("Эффекты", "Конфиг эффектов пуст или не загружен.")
            return
        EffectWindow(self, effects, on_ready=self._append_extra)

    def _open_boss(self):
        mobs = self.cfg.mobs
        drop_splitter = self.cfg.get_meta("drop_chance_splitter", "-=-")
        BossWindow(self, mobs, drop_splitter, on_ready=self._append_extra)

    def _open_trim(self):
        trims = self.cfg.trims
        if not trims:
            messagebox.showinfo("Отделка", "Конфиг отделки пуст для этой версии.")
            return
        TrimWindow(self, trims, on_ready=self._append_extra)

    def _append_extra(self, text: str):
        """Результат окон «эффект», «босс» и «отделка» (строки для «Допов») добавляется в конец поля."""
        if "extra" not in self.fields or self._get_current_index() == -1:
            self.status_var.set("Выберите предмет, чтобы добавить допы")
            return
        current = self._get_field("extra").rstrip("\n")
        self._set_field("extra", (current + "\n" if current else "") + text)
        preview = (text if len(text) < 50 else text[:47] + "...").replace("\n", " ")
        self.status_var.set(f"Добавлено в «Допы»: {preview}")

    def _copy_to_clipboard(self, text: str):
        """Копирует сгенерированный текст в буфер обмена."""
        self.clipboard_clear()
        self.clipboard_append(text)

        # Показываем короткое уведомление в статус-баре
        preview = (text if len(text) < 50 else text[:47] + "...").replace('\n', '')
        self.status_var.set(f"Скопировано в буфер: {preview}")

    def _insert_trigger(self, text):
        """Вставляет триггер (например, 'Когда в ведущей руке:')
        в активное многострочное поле и переводит каретку на новую строку."""
        # Ищем виджет, который сейчас в фокусе
        focused = self.focus_get()

        # Проверяем, что фокус на текстовом поле
        if isinstance(focused, tk.Text):
            # Вставляем текст с переносом строки в конце
            focused.insert("insert", text + "\n")
            focused.see("insert")
        else:
            # Если фокус не на текстовом поле, просто копируем в буфер
            self._copy_to_clipboard(text)

    # ------------------------------------------------------------------
    # Отправка формы
    # ------------------------------------------------------------------
    def _form_values(self, item):
        values = {key: getattr(item, key, "") for key in self._item_field_keys()}
        values["author"] = APP_CONFIG.get("nickname", "")
        return values

    def _validate_for_send(self, item):
        problems = []
        if not item.name.strip() or item.name.strip() == "Без имени":
            problems.append("Не указано название.")
        if not item.item_type.strip():
            problems.append("Не указан предмет.")
        elif self.cfg.items_bukkit and not self._match_item_type(item.item_type.strip()):
            problems.append(f"Предмет «{item.item_type}» не найден в списке предметов.")
        if item.rarity not in RARITIES:
            problems.append("Не выбрана редкость.")
        if not APP_CONFIG.get("nickname", "").strip():
            problems.append("Не указан ник автора (Программа → Настройки программы).")
        return problems

    def _open_browser(self, url):
        try:
            return bool(webbrowser.open(url))
        except Exception:
            return False

    def send_form(self):
        """Собирает ссылку на форму ветки из данных предмета, копирует её в буфер и открывает в браузере."""
        if self.current_uid:
            self.apply_current(silent=True)
        idx = self._get_current_index()
        if idx == -1:
            messagebox.showinfo("Отправка формы", "Выберите предмет.")
            return
        item = self.project.items[idx]

        problems = self._validate_for_send(item)
        if problems:
            messagebox.showerror("Отправка формы",
                                 "Исправьте перед отправкой:\n\n• " + "\n• ".join(problems))
            return

        url = build_form_url(self.branch, self._form_values(item))
        self._persist()

        self.clipboard_clear()
        self.clipboard_append(url)
        self.update()  # чтобы буфер обмена сохранился

        if self._open_browser(url):
            self.status_var.set("Ссылка на форму скопирована в буфер и открыта в браузере")
        else:
            self.status_var.set("Ссылка на форму скопирована в буфер. Браузер открыть не удалось — "
                                "вставьте ссылку в адресную строку (Ctrl+V)")

        if len(url) > FORM_URL_WARN_LENGTH:
            messagebox.showwarning(
                "Длинная ссылка",
                f"Ссылка очень длинная ({len(url)} символов): браузер или форма могут принять её не полностью.\n"
                f"Проверьте заполненные поля в форме или сократите описание.")

    # ------------------------------------------------------------------
    # Сохранение проекта
    # ------------------------------------------------------------------
    def _dump_project(self):
        return json.dumps(self.project.to_dict(), ensure_ascii=False, sort_keys=True)

    def _persist(self, only_if_changed=False):
        """Записывает проект на диск. True — запись выполнена."""
        data = self._dump_project()
        if only_if_changed and data == self._last_saved:
            return False
        try:
            save_project(self.project)
        except OSError as e:
            self.status_var.set(f"Не удалось сохранить проект: {e}")
            return False
        self._last_saved = data
        return True

    def save_now(self):
        if self.current_uid:
            self.apply_current(silent=True)
        if self._persist():
            idx = self._get_current_index()
            if idx != -1:
                self._baseline = ProjectItem.from_dict(self.project.items[idx].to_dict())
            self.status_var.set("Проект сохранён")

    def _autosave_tick(self):
        try:
            if self.current_uid:
                self.apply_current(silent=True)
            self._persist(only_if_changed=True)
        finally:
            self.after(AUTOSAVE_INTERVAL_MS, self._autosave_tick)

    def _close(self):
        if self.current_uid:
            self.apply_current(silent=True)
        self._persist()
        self.destroy()
