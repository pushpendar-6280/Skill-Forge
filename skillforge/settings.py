"""User settings with defaults."""
from . import storage
from .models import DEFAULT_CATEGORIES

DEFAULTS = {
    "user_name": "Learner",
    "default_category": "Programming",
    "default_target_hours": 50,
    "categories": DEFAULT_CATEGORIES,
}


class Settings:
    def __init__(self, path=storage.SETTINGS_FILE):
        self.path = path
        self.data = {**DEFAULTS, **storage.load_settings(path)}

    def get(self, key):
        return self.data[key]

    def set(self, key, value):
        self.data[key] = value
        self.save()

    def add_category(self, name):
        if name not in self.data["categories"]:
            self.data["categories"].append(name)
            self.save()

    def save(self):
        storage.save_settings(self.data, self.path)
