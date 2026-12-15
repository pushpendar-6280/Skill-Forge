"""Menu-driven console interface."""
from . import analytics, exporter
from .models import LEVELS, STATUSES, progress
from .settings import Settings
from .tracker import SkillTracker

LINE = "=" * 72


# ---------- input helpers ----------
def ask(prompt, default=None):
    suffix = f" [{default}]" if default not in (None, "") else ""
    value = input(f"{prompt}{suffix}: ").strip()
    return value or (default if default is not None else "")


def ask_required(prompt):
    while True:
        value = input(f"{prompt}: ").strip()
        if value:
            return value
        print("  ! This field is required.")


def ask_number(prompt, default=None, minimum=0.0):
    while True:
        raw = ask(prompt, default)
        try:
            number = float(raw)
            if number > minimum or (minimum == 0.0 and number > 0):
                return number
            print(f"  ! Enter a number greater than {minimum}.")
        except ValueError:
            print("  ! Enter a valid number.")


def ask_int(prompt):
    try:
        return int(input(f"{prompt}: ").strip())
    except ValueError:
        print("  ! Enter a valid number.")
        return None


def choose(prompt, options, default=None, allow_blank=False):
    print(f"{prompt}:")
    for i, opt in enumerate(options, 1):
        print(f"  {i}. {opt}")
    while True:
        raw = ask("Choose number" + (" (blank to skip)" if allow_blank else ""), default)
        if allow_blank and raw == "":
            return None
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1]
        print("  ! Invalid choice.")


def show_table(skills):
    if not skills:
        print("\n  No skills found.\n")
        return
    print(f"\n{'ID':<4}{'Skill':<22}{'Category':<13}{'Level':<13}{'Status':<13}{'Hours':>7}{'Goal':>6}  Progress")
    print("-" * 100)
    for s in skills:
        print(f"{s['id']:<4}{s['name'][:20]:<22}{s['category'][:11]:<13}{s['level'][:11]:<13}"
              f"{s['status']:<13}{s['hours_logged']:>7.1f}{s['target_hours']:>6.0f}  {analytics.bar(progress(s), 15)}")
    print()


# ---------- app ----------
class App:
    def __init__(self):
        self.tracker = SkillTracker()
        self.settings = Settings()

    def pick_skill(self):
        show_table(self.tracker.skills)
        if not self.tracker.skills:
            return None
        sid = ask_int("Enter skill ID")
        try:
            return self.tracker.get(sid) if sid is not None else None
        except KeyError as e:
            print(f"  ! {e.args[0]}")
            return None

    # --- actions ---
    def add_skill(self):
        print("\n-- Add Skill --")
        name = ask_required("Skill name")
        category = choose("Category", self.settings.get("categories"))
        level = choose("Current level", LEVELS, default="1")
        target = ask_number("Target hours", self.settings.get("default_target_hours"))
        notes = ask("Notes (optional)")
        try:
            s = self.tracker.add(name, category, level, target, notes)
            print(f"  ✓ Added '{s['name']}' (ID {s['id']}).")
        except ValueError as e:
            print(f"  ! {e}")

    def view_skills(self):
        print("\n-- All Skills --")
        show_table(self.tracker.filter(sort_by=ask("Sort by (id/name/hours/category)", "id")))

    def update_skill(self):
        print("\n-- Update Skill (blank = keep current) --")
        s = self.pick_skill()
        if not s:
            return
        name = ask("Name", s["name"])
        category = ask("Category (name)", s["category"])
        level = ask(f"Level ({'/'.join(LEVELS)})", s["level"])
        if level not in LEVELS:
            print("  ! Invalid level, keeping current.")
            level = s["level"]
        target = ask_number("Target hours", s["target_hours"])
        notes = ask("Notes", s["notes"])
        try:
            self.tracker.update(s["id"], name=name, category=category, level=level, target_hours=target, notes=notes)
            print("  ✓ Updated.")
        except ValueError as e:
            print(f"  ! {e}")

    def delete_skill(self):
        print("\n-- Delete Skill --")
        s = self.pick_skill()
        if s and ask(f"Delete '{s['name']}'? (y/n)", "n").lower() == "y":
            self.tracker.delete(s["id"])
            print("  ✓ Deleted.")

    def track_skill(self):
        print("\n-- Log Practice Session --")
        s = self.pick_skill()
        if not s:
            return
        hours = ask_number("Hours practiced")
        note = ask("What did you work on? (optional)")
        s = self.tracker.log_hours(s["id"], hours, note)
        print(f"  ✓ Logged. {s['name']}: {s['hours_logged']:.1f}/{s['target_hours']:.0f} h  {analytics.bar(progress(s))}  [{s['status']}]")

    def view_history(self):
        print("\n-- Practice History --")
        s = self.pick_skill()
        if not s:
            return
        if not s["log"]:
            print("  No sessions logged yet.")
        for entry in s["log"]:
            print(f"  {entry['date']}  {entry['hours']:>5.1f} h  {entry['note']}")

    def filter_skills(self):
        print("\n-- Filter Skills (blank = any) --")
        category = choose("Category", self.settings.get("categories"), allow_blank=True)
        status = choose("Status", STATUSES, allow_blank=True)
        level = choose("Level", LEVELS, allow_blank=True)
        keyword = ask("Keyword in name/notes")
        show_table(self.tracker.filter(category, status, level, keyword or None))

    def summary(self):
        print(f"\n{LINE}\n SUMMARY ANALYTICS\n{LINE}")
        data = analytics.summarize(self.tracker.skills)
        if not data:
            print("  No data yet. Add some skills first.")
            return
        print(f"  Total skills      : {data['total_skills']}")
        print(f"  Total hours       : {data['total_hours']}")
        print(f"  Sessions logged   : {data['sessions']}")
        print(f"  Average progress  : {data['avg_progress']}%")
        print(f"  Most practiced    : {data['most_practiced'][0]} ({data['most_practiced'][1]} h)")
        print("\n  By status:")
        for st, n in data["by_status"].items():
            print(f"    {st:<12} {n}")
        print("\n  By category:")
        for cat, v in data["by_category"].items():
            print(f"    {cat:<14} {v['count']} skill(s), {v['hours']:.1f} h")

    def export(self):
        print("\n-- Export --")
        fmt = choose("Format", ["CSV", "PDF"])
        skills = self.tracker.skills
        if not skills:
            print("  ! Nothing to export.")
            return
        path = exporter.export_csv(skills) if fmt == "CSV" else exporter.export_pdf(skills)
        print(f"  ✓ Saved to {path}")

    def settings_menu(self):
        print("\n-- Settings --")
        print(f"  1. User name        : {self.settings.get('user_name')}")
        print(f"  2. Default category : {self.settings.get('default_category')}")
        print(f"  3. Default target h : {self.settings.get('default_target_hours')}")
        print("  4. Add category")
        print("  0. Back")
        c = ask("Choice")
        if c == "1":
            self.settings.set("user_name", ask_required("New name"))
        elif c == "2":
            self.settings.set("default_category", choose("Category", self.settings.get("categories")))
        elif c == "3":
            self.settings.set("default_target_hours", ask_number("Default target hours"))
        elif c == "4":
            self.settings.add_category(ask_required("New category"))
        else:
            return
        print("  ✓ Settings saved.")

    def run(self):
        menu = [
            ("Add skill", self.add_skill), ("View all skills", self.view_skills),
            ("Update skill", self.update_skill), ("Delete skill", self.delete_skill),
            ("Log practice hours", self.track_skill), ("View practice history", self.view_history),
            ("Filter skills", self.filter_skills), ("Summary analytics", self.summary),
            ("Export (CSV / PDF)", self.export), ("Settings", self.settings_menu),
        ]
        while True:
            print(f"\n{LINE}\n SkillForge - Personal Skill Growth Tracker   (Hello, {self.settings.get('user_name')}!)\n{LINE}")
            for i, (label, _) in enumerate(menu, 1):
                print(f"  {i:>2}. {label}")
            print("   0. Exit")
            choice = ask("Select option")
            if choice == "0":
                print("Keep growing. Goodbye!")
                return
            if choice.isdigit() and 1 <= int(choice) <= len(menu):
                try:
                    menu[int(choice) - 1][1]()
                except (KeyboardInterrupt, EOFError):
                    print("\n  (cancelled)")
            else:
                print("  ! Invalid option.")
