"""Core operations: add / update / delete / track / filter."""
from . import storage
from .models import make_skill, derive_status, today, now, STATUSES


class SkillTracker:
    def __init__(self, path=storage.SKILLS_FILE):
        self.path = path
        self.skills = storage.load_skills(path)

    # ---------- persistence ----------
    def save(self):
        storage.save_skills(self.skills, self.path)

    def _next_id(self):
        return max((s["id"] for s in self.skills), default=0) + 1

    # ---------- CRUD ----------
    def add(self, name, category, level, target_hours, notes=""):
        if self.find_by_name(name):
            raise ValueError(f"Skill '{name}' already exists.")
        skill = make_skill(self._next_id(), name, category, level, target_hours, notes)
        self.skills.append(skill)
        self.save()
        return skill

    def get(self, skill_id):
        for s in self.skills:
            if s["id"] == skill_id:
                return s
        raise KeyError(f"No skill with id {skill_id}.")

    def find_by_name(self, name):
        return next((s for s in self.skills if s["name"].lower() == name.lower()), None)

    def update(self, skill_id, **changes):
        skill = self.get(skill_id)
        allowed = {"name", "category", "level", "target_hours", "notes"}
        for key, value in changes.items():
            if key not in allowed:
                raise ValueError(f"Cannot update field '{key}'.")
            if value is not None:
                skill[key] = float(value) if key == "target_hours" else value
        skill["status"] = derive_status(skill)
        skill["updated"] = now()
        self.save()
        return skill

    def delete(self, skill_id):
        skill = self.get(skill_id)
        self.skills.remove(skill)
        self.save()
        return skill

    # ---------- tracking ----------
    def log_hours(self, skill_id, hours, note=""):
        if hours <= 0:
            raise ValueError("Hours must be greater than zero.")
        skill = self.get(skill_id)
        skill["log"].append({"date": today(), "hours": float(hours), "note": note})
        skill["hours_logged"] = round(skill["hours_logged"] + hours, 2)
        skill["status"] = derive_status(skill)
        skill["updated"] = now()
        self.save()
        return skill

    # ---------- filtering ----------
    def filter(self, category=None, status=None, level=None, keyword=None, sort_by="id"):
        result = self.skills
        if category:
            result = [s for s in result if s["category"].lower() == category.lower()]
        if status:
            result = [s for s in result if s["status"].lower() == status.lower()]
        if level:
            result = [s for s in result if s["level"].lower() == level.lower()]
        if keyword:
            k = keyword.lower()
            result = [s for s in result if k in s["name"].lower() or k in s["notes"].lower()]
        keys = {
            "id": lambda s: s["id"],
            "name": lambda s: s["name"].lower(),
            "hours": lambda s: -s["hours_logged"],
            "category": lambda s: s["category"].lower(),
        }
        return sorted(result, key=keys.get(sort_by, keys["id"]))
