"""
Загрузка конфигов для подстановщиков (клише, эффекты, мобы, отделки, типы предметов).

Читает ту же папку config/, что и Collection Studio: config/config.yml ->
pathfinder_config -> пути к остальным файлам (с подстановкой %VER% версии режима).
Нужны только modes, meta, patterns и по режиму: items_bukkit, effects, mobs, trims.
"""
import os
import sys

try:
    import yaml
except ImportError:
    yaml = None

# Файлы, зависящие от режима: атрибут -> ключ в pathfinder
_PER_MODE = {
    "items_bukkit": "items_bukkit",
    "effects": "effects",
    "mobs": "mobs",
    "trims": "trims",
}


def find_config_root() -> str:
    """Папка, где лежит config/config.yml: рядом с программой, затем текущая папка."""
    program_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [program_dir, os.getcwd()]
    if getattr(sys, "frozen", False):  # собранное приложение (PyInstaller)
        candidates.insert(0, os.path.dirname(sys.executable))
    for root in candidates:
        if os.path.exists(os.path.join(root, "config", "config.yml")):
            return root
    return candidates[0]


class ConfigManager:
    def __init__(self, root_dir: str = "."):
        self.root = root_dir
        self.meta = {}
        self.modes = {}
        self.patterns = {}
        self.pathfinder = {}
        self.items_bukkit = {}
        self.effects = {}
        self.mobs = {}
        self.trims = {}
        self.loaded_mode = None
        self._cache = {name: {} for name in _PER_MODE}
        self.errors = []

        self._load_base()

    def _read_yaml(self, path: str) -> dict:
        if yaml is None:
            msg = "PyYAML не установлен. Установите: pip install pyyaml"
            if msg not in self.errors:
                self.errors.append(msg)
            return {}
        full = path if os.path.isabs(path) else os.path.join(self.root, path)
        if not os.path.exists(full):
            self.errors.append(f"Не найден конфиг: {full}")
            return {}
        try:
            with open(full, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        except Exception as e:
            self.errors.append(f"Ошибка чтения {full}: {e}")
            return {}

    def _load_base(self):
        main_cfg = self._read_yaml("config/config.yml")
        if not main_cfg:
            self.errors.append("config/config.yml не найден или пуст")
            return

        pathfinder_path = main_cfg.get("pathfinder_config")
        if not pathfinder_path:
            self.errors.append("pathfinder_config не указан в config/config.yml")
            return

        self.pathfinder = self._read_yaml(pathfinder_path)
        if not self.pathfinder:
            return

        modes_path = self.pathfinder.get("modes_config")
        if modes_path:
            raw_modes = self._read_yaml(modes_path)
            self.modes = {k: v for k, v in raw_modes.items()
                          if k != "default_mode" and isinstance(v, dict)}

        meta_path = self.pathfinder.get("meta_config")
        if meta_path:
            self.meta = self._read_yaml(meta_path)

        patterns_path = self.pathfinder.get("patterns_config")
        if patterns_path:
            self.patterns = self._read_yaml(patterns_path)

    def load_for_mode(self, mode_key: str) -> bool:
        """Загружает данные режима. False — режима нет в modes (данные режима пусты)."""
        if not mode_key or mode_key not in self.modes:
            for name in _PER_MODE:
                setattr(self, name, {})
            self.loaded_mode = None
            return False

        version = self.modes[mode_key].get("version", "1.12")
        for name, path_key in _PER_MODE.items():
            if mode_key not in self._cache[name]:
                path = self.pathfinder.get(path_key)
                self._cache[name][mode_key] = (
                    self._read_yaml(path.replace("%VER%", str(version))) if path else {})
            setattr(self, name, self._cache[name][mode_key])
        self.loaded_mode = mode_key
        return True

    def get_item_types(self):
        return sorted(self.items_bukkit.keys())

    def get_modes(self):
        return self.modes

    def get_meta(self, key, default=None):
        return self.meta.get(key, default)
