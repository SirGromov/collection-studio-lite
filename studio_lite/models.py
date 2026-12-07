import uuid
from dataclasses import dataclass, field, asdict
from typing import List


@dataclass
class ProjectItem:
    name: str = "Новый предмет"
    enchantments: str = ""      # SkyBlock: чары 1.12, Survival: чары
    enchantments_16: str = ""   # только SkyBlock
    description: str = ""
    stats: str = ""             # SkyBlock: атрибуты 1.12, Survival: атрибуты
    stats_16: str = ""          # только SkyBlock
    item_type: str = "камень"
    rarity: str = "Обычная"
    extra: str = ""             # «Допы»
    uid: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self):
        return asdict(self)

    @staticmethod
    def from_dict(d):
        known = ProjectItem.__dataclass_fields__
        item = ProjectItem(**{k: str(v) for k, v in d.items() if k in known and k != "uid" and v is not None})
        if d.get("uid"):
            item.uid = str(d["uid"])
        return item


@dataclass
class Project:
    items: List[ProjectItem] = field(default_factory=list)

    def to_dict(self):
        return {"format": 1, "items": [i.to_dict() for i in self.items]}

    @staticmethod
    def from_dict(d):
        return Project(items=[ProjectItem.from_dict(x) for x in d.get("items", []) if isinstance(x, dict)])
