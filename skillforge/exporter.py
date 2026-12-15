"""Export to CSV and PDF (pure standard library - no dependencies)."""
import csv
from datetime import datetime
from pathlib import Path

from . import storage
from .models import progress

COLUMNS = ["id", "name", "category", "level", "status", "hours_logged", "target_hours", "progress_%", "created", "updated", "notes"]


def _rows(skills):
    for s in skills:
        yield [s["id"], s["name"], s["category"], s["level"], s["status"], s["hours_logged"],
               s["target_hours"], round(progress(s), 1), s["created"], s["updated"], s["notes"]]


def _target(filename, ext):
    storage.EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    if filename:
        return Path(filename)
    return storage.EXPORT_DIR / f"skills_{datetime.now():%Y%m%d_%H%M%S}.{ext}"


def export_csv(skills, filename=None):
    path = _target(filename, "csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        w.writerows(_rows(skills))
    return path


def _pdf_escape(text):
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def export_pdf(skills, filename=None, title="SkillForge - Skill Report"):
    """Write a simple multi-page text PDF using the built-in Courier font."""
    path = _target(filename, "pdf")
    lines = [title, f"Generated: {datetime.now():%Y-%m-%d %H:%M}", "=" * 90, ""]
    lines.append(f"{'ID':<4}{'Skill':<24}{'Category':<14}{'Level':<14}{'Status':<13}{'Hrs':>6}{'Goal':>6}{'%':>7}")
    lines.append("-" * 90)
    for s in skills:
        lines.append(f"{s['id']:<4}{s['name'][:22]:<24}{s['category'][:12]:<14}{s['level'][:12]:<14}"
                     f"{s['status']:<13}{s['hours_logged']:>6.1f}{s['target_hours']:>6.0f}{progress(s):>7.1f}")
    lines += ["-" * 90, f"Total skills: {len(skills)}   Total hours: {sum(s['hours_logged'] for s in skills):.1f}"]

    per_page = 62
    pages = [lines[i:i + per_page] for i in range(0, len(lines), per_page)] or [[]]

    objs = {}
    objs[1] = "<< /Type /Catalog /Pages 2 0 R >>"
    kids = " ".join(f"{4 + 2 * i} 0 R" for i in range(len(pages)))
    objs[2] = f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>"
    objs[3] = "<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>"
    for i, page in enumerate(pages):
        content_id, page_id = 5 + 2 * i, 4 + 2 * i
        stream = "BT /F1 8.5 Tf 12 TL 40 800 Td\n"
        for line in page:
            stream += f"({_pdf_escape(line)}) Tj T*\n"
        stream += "ET"
        objs[content_id] = f"<< /Length {len(stream.encode('latin-1', 'replace'))} >>\nstream\n{stream}\nendstream"
        objs[page_id] = (f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
                         f"/Resources << /Font << /F1 3 0 R >> >> /Contents {content_id} 0 R >>")

    out = bytearray(b"%PDF-1.4\n")
    offsets = {}
    for n in sorted(objs):
        offsets[n] = len(out)
        out += f"{n} 0 obj\n{objs[n]}\nendobj\n".encode("latin-1", "replace")
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    for n in sorted(objs):
        out += f"{offsets[n]:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode()
    Path(path).write_bytes(bytes(out))
    return path
