"""
Поля Google-форм и сборка ссылки с предзаполненными данными.

Описание полей — единственный источник правды: по нему строится и редактор
(какие поля показывать и в каком порядке), и ссылка на форму.
"""
from dataclasses import dataclass
from typing import Dict, Tuple
from urllib.parse import quote_plus, urlencode


@dataclass(frozen=True)
class FormField:
    key: str            # имя поля предмета (ProjectItem) или "author"
    label: str          # подпись в редакторе
    entry: str          # идентификатор вопроса формы (entry.NNN)
    widget: str = "text"  # entry | text | combo | combo_entry | author
    height: int = 3     # высота многострочного поля
    row: str = ""       # соседние поля с одинаковым row стоят в одной строке
    weight: int = 1     # ширина поля в строке


@dataclass(frozen=True)
class Branch:
    key: str
    title: str
    mode: str           # mode (version) для конфигов студии
    form_id: str
    fields: Tuple[FormField, ...]


SKYBLOCK = Branch(
    key="skyblock",
    title="SkyBlock",
    mode="21sbc",
    form_id="1FAIpQLSddCeIBYDQxT5yhXhD8tKNGVuI_bO4CabhalcH7dOzALaj6Og",
    fields=(
        FormField("name", "Название", "entry.1894800443", "entry"),
        FormField("enchantments", "Чары 1.12", "entry.647149151", "text", 6, row="enchants"),
        FormField("enchantments_16", "Чары 1.16", "entry.200248960", "text", 6, row="enchants"),
        FormField("description", "Описание", "entry.17048916", "text", 8),
        FormField("stats", "Атрибуты 1.12", "entry.2134040657", "text", 7, row="stats"),
        FormField("stats_16", "Атрибуты 1.16", "entry.1790913121", "text", 7, row="stats"),
        FormField("rarity", "Редкость", "entry.1292235233", "combo", row="meta", weight=2),
        FormField("item_type", "Предмет", "entry.2063628981", "combo_entry", row="meta", weight=3),
        FormField("author", "Автор (из настроек)", "entry.515427068", "author", row="meta", weight=2),
        FormField("extra", "Допы", "entry.2142575379", "text", 6),
    ),
)

SURVIVAL = Branch(
    key="survival",
    title="Survival",
    mode="21sv",
    form_id="1FAIpQLSezUrGenYrwoWXo2zZEJH10oFhNRhaPH4D-p8020z0_kauCjg",
    fields=(
        FormField("name", "Название", "entry.255030", "entry"),
        FormField("enchantments", "Чары", "entry.18377317", "text", 6),
        FormField("description", "Описание", "entry.1194978305", "text", 8),
        FormField("stats", "Атрибуты", "entry.1841629674", "text", 7),
        FormField("rarity", "Редкость", "entry.1542128947", "combo", row="meta", weight=2),
        FormField("item_type", "Предмет", "entry.1693507311", "combo_entry", row="meta", weight=3),
        FormField("author", "Автор (из настроек)", "entry.1978829460", "author", row="meta", weight=2),
        FormField("extra", "Допы", "entry.746398413", "text", 6),
    ),
)

BRANCHES: Dict[str, Branch] = {b.key: b for b in (SKYBLOCK, SURVIVAL)}
DEFAULT_BRANCH = SKYBLOCK.key


def form_base_url(branch_key: str) -> str:
    return f"https://docs.google.com/forms/d/e/{BRANCHES[branch_key].form_id}/viewform"


def _clean(value) -> str:
    return str(value or "").replace("\r\n", "\n").replace("\r", "\n").strip()


def build_form_url(branch_key: str, values: Dict[str, str]) -> str:
    """
    Ссылка на форму ветки с предзаполненными полями.

    values — значения по ключам полей (name, enchantments, ..., author).
    Пустые поля пропускаются (форма оставит их пустыми), порядок — как в форме.
    """
    branch = BRANCHES[branch_key]
    params = [("usp", "pp_url")]
    for field in branch.fields:
        value = _clean(values.get(field.key, ""))
        if value:
            params.append((field.entry, value))
    # пробел -> «+», перенос строки -> %0A (так же, как в ссылках самой формы)
    return form_base_url(branch_key) + "?" + urlencode(params, quote_via=quote_plus)
