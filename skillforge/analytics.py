"""Summary analytics."""
from collections import defaultdict
from .models import progress, STATUSES


def summarize(skills):
    if not skills:
        return None
    total_hours = sum(s["hours_logged"] for s in skills)
    by_category = defaultdict(lambda: {"count": 0, "hours": 0.0})
    for s in skills:
        by_category[s["category"]]["count"] += 1
        by_category[s["category"]]["hours"] += s["hours_logged"]
    by_status = {st: sum(1 for s in skills if s["status"] == st) for st in STATUSES}
    top = max(skills, key=lambda s: s["hours_logged"])
    avg_progress = sum(progress(s) for s in skills) / len(skills)
    sessions = sum(len(s["log"]) for s in skills)
    return {
        "total_skills": len(skills),
        "total_hours": round(total_hours, 2),
        "sessions": sessions,
        "avg_progress": round(avg_progress, 1),
        "by_category": dict(by_category),
        "by_status": by_status,
        "most_practiced": (top["name"], top["hours_logged"]),
    }


def bar(percent, width=20):
    filled = int(round(percent / 100 * width))
    return "[" + "#" * filled + "-" * (width - filled) + f"] {percent:5.1f}%"
