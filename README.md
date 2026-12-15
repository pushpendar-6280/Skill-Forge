# SkillForge – Personal Skill Growth Tracker

A menu-driven, console-based Python application to manage, track and monitor your personal skill growth.
Built with lists, dictionaries, loops, file handling and modular programming. Data persists in JSON between sessions.

## Block Diagram

```
User → Menu Controller → Core Operations (Add/Update/Delete · Track Skill · Filter)
                              ├─ Settings
                              ├─ Filters → Summary Analytics ─┐
                              ├─ Export PDF/CSV               ├→ Output Display
                              └─ Summary Analytics ───────────┘
```

## Features

- Add, update, delete and manage skills
- Categories, levels and status; filter by category / status / level / keyword
- Log practice hours with notes; automatic status (Not Started → In Progress → Completed) and progress bars
- Persistent JSON storage (atomic writes, corrupt-file recovery)
- Summary analytics: totals, average progress, most practiced, by category / status
- Export to CSV and PDF (no external libraries needed)
- Settings: user name, default category, default target hours, custom categories
- Lightweight and user-friendly; easy to extend to GUI / web

## Project Structure

```
SkillForge/
├── main.py                 # entry point
├── skillforge/
│   ├── models.py           # skill structure, levels, progress
│   ├── storage.py          # JSON file handling
│   ├── tracker.py          # add / update / delete / track / filter
│   ├── analytics.py        # summary statistics
│   ├── exporter.py         # CSV + PDF export
│   ├── settings.py         # user settings
│   └── ui.py               # menu-driven interface
├── tests/test_skillforge.py
├── data/                   # skills.json, settings.json (auto-created)
└── exports/                # generated CSV / PDF
```

## Run

```bash
python main.py
```

## Test

```bash
python -m unittest discover -s tests -v
```

## Expected Outcome

Hands-on experience in Python programming, problem-solving and structured application development, resulting in a
functional console system that can later be expanded into a GUI or web-based solution.
