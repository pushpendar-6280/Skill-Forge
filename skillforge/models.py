"""Data model helpers: a skill is a plain dictionary (JSON friendly)."""
from datetime import datetime

LEVELS = ["Beginner", "Intermediate", "Advanced", "Expert"]
STATUSES = ["Not Started", "In Progress", "Completed"]
DEFAULT_CATEGORIES = ["Programming", "Design", "Language", "Music", "Fitness", "Soft Skills", "Other"]


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def today():
    return datetime.now().strftime("%Y-%m-%d")


def make_skill(skill_id, name, category, level, target_hours, notes=""):
    return {
        "id": skill_id,
        "name": name,
        "category": category,
        "level": level,
        "target_hours": float(target_hours),
        "hours_logged": 0.0,
        "status": "Not Started",
        "notes": notes,
        "created": now(),
        "updated": now(),
        "log": [],  # list of {"date", "hours", "note"}
    }


def progress(skill):
    """Progress percentage (0-100) toward the target hours."""
    target = skill.get("target_hours", 0)
    if target <= 0:
        return 100.0 if skill.get("hours_logged", 0) > 0 else 0.0
    return min(100.0, skill["hours_logged"] / target * 100)


def derive_status(skill):
    if skill["hours_logged"] <= 0:
        return "Not Started"
    if skill["hours_logged"] >= skill["target_hours"]:
        return "Completed"
    return "In Progress"
