from .app_config import APP_CONFIG
from .windows.editor import EditorWindow
from .windows.welcome import WelcomeWindow


def needs_welcome() -> bool:
    return not APP_CONFIG.get("configured") or not str(APP_CONFIG.get("nickname", "")).strip()


def main():
    if needs_welcome():
        welcome = WelcomeWindow()
        welcome.mainloop()
        if not welcome.completed:  # окно закрыли, не завершив настройку
            return
    EditorWindow().mainloop()
