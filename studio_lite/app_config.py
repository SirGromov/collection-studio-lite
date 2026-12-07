"""Настройки программы: ник автора, ветка, тема. Хранятся в папке пользователя."""
import json
import os

from .constants import APP_CONFIG_FILE, DATA_DIR
from .form import BRANCHES, DEFAULT_BRANCH

DEFAULTS = {"configured": False, "nickname": "", "branch": DEFAULT_BRANCH, "theme": "dark"}


def load_app_config() -> dict:
    cfg = dict(DEFAULTS)
    try:
        with open(APP_CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            cfg.update({k: v for k, v in data.items() if k in DEFAULTS})
    except (OSError, ValueError):
        pass
    if cfg["branch"] not in BRANCHES:
        cfg["branch"] = DEFAULT_BRANCH
    if cfg["theme"] not in ("dark", "light"):
        cfg["theme"] = "dark"
    return cfg


def save_app_config(cfg: dict) -> None:
    """Сохраняет настройки; при ошибке записи выбрасывает OSError."""
    os.makedirs(os.path.dirname(APP_CONFIG_FILE) or DATA_DIR, exist_ok=True)
    tmp = APP_CONFIG_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    os.replace(tmp, APP_CONFIG_FILE)


APP_CONFIG = load_app_config()


def get_branch() -> str:
    branch = APP_CONFIG.get("branch", DEFAULT_BRANCH)
    return branch if branch in BRANCHES else DEFAULT_BRANCH
