"""Persistent storage using JSON files (atomic writes)."""
import json
import os
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
EXPORT_DIR = BASE_DIR / "exports"
SKILLS_FILE = DATA_DIR / "skills.json"
SETTINGS_FILE = DATA_DIR / "settings.json"


def _read(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default
    except json.JSONDecodeError:
        # Keep the corrupt file for inspection, start fresh.
        os.replace(path, str(path) + ".corrupt")
        return default


def _write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def load_skills(path=SKILLS_FILE):
    return _read(path, [])


def save_skills(skills, path=SKILLS_FILE):
    _write(path, skills)


def load_settings(path=SETTINGS_FILE):
    return _read(path, {})


def save_settings(settings, path=SETTINGS_FILE):
    _write(path, settings)
