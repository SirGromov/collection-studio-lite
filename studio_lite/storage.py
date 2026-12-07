"""Единственный проект программы: создаётся при первом запуске и сохраняется автоматически."""
import json
import os
import time
from typing import Optional, Tuple

from .constants import DATA_DIR, PROJECT_FILE
from .models import Project, ProjectItem


def new_project() -> Project:
    return Project(items=[ProjectItem()])


def project_exists() -> bool:
    return os.path.exists(PROJECT_FILE)


def save_project(project: Project) -> None:
    """Атомарная запись: сначала во временный файл, затем подмена."""
    os.makedirs(os.path.dirname(PROJECT_FILE) or DATA_DIR, exist_ok=True)
    tmp = PROJECT_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(project.to_dict(), f, ensure_ascii=False, indent=2)
    os.replace(tmp, PROJECT_FILE)


def create_project_if_missing() -> bool:
    """Создаёт проект при первом запуске. True — если создан сейчас."""
    if project_exists():
        return False
    save_project(new_project())
    return True


def load_or_create_project() -> Tuple[Project, Optional[str]]:
    """
    Загружает проект; если файла нет — создаёт новый.
    Повреждённый файл не затирается: он переименовывается, и возвращается предупреждение.
    """
    if not project_exists():
        project = new_project()
        save_project(project)
        return project, None
    try:
        with open(PROJECT_FILE, "r", encoding="utf-8") as f:
            project = Project.from_dict(json.load(f))
        if not project.items:
            project.items.append(ProjectItem())
        return project, None
    except (OSError, ValueError, AttributeError) as e:
        broken = f"{PROJECT_FILE}.broken-{time.strftime('%Y%m%d-%H%M%S')}"
        try:
            os.replace(PROJECT_FILE, broken)
        except OSError:
            broken = PROJECT_FILE
        project = new_project()
        save_project(project)
        return project, (f"Файл проекта не удалось прочитать ({e}).\n"
                         f"Он сохранён как {broken}, создан новый проект.")
