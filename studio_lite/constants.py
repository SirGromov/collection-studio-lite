import os

APP_NAME = "Collection Studio Lite"

RARITIES = ["Обычная", "Редкая", "Эпическая", "Мифическая",
            "Легендарная", "Запрещённая", "Дроп из босса"]

# Настройки программы и единственный проект хранятся в папке пользователя
DATA_DIR = os.path.join(os.path.expanduser("~"), ".collection_studio_lite")
APP_CONFIG_FILE = os.path.join(DATA_DIR, "config.json")
PROJECT_FILE = os.path.join(DATA_DIR, "project.json")

# Как часто проект сохраняется автоматически (мс)
AUTOSAVE_INTERVAL_MS = 30_000

# Ссылка длиннее этого значения может не открыться в браузере или форме
FORM_URL_WARN_LENGTH = 8000
