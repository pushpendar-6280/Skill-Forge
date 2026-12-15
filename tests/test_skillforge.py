import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from skillforge.tracker import SkillTracker
from skillforge import analytics, exporter


class TestSkillForge(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "skills.json")
        self.t = SkillTracker(self.path)

    def test_add_update_delete(self):
        s = self.t.add("Python", "Programming", "Beginner", 10)
        self.t.update(s["id"], level="Advanced")
        self.assertEqual(self.t.get(s["id"])["level"], "Advanced")
        self.t.delete(s["id"])
        self.assertEqual(self.t.skills, [])

    def test_duplicate_rejected(self):
        self.t.add("Python", "Programming", "Beginner", 10)
        with self.assertRaises(ValueError):
            self.t.add("python", "Programming", "Beginner", 10)

    def test_logging_and_status(self):
        s = self.t.add("Guitar", "Music", "Beginner", 2)
        self.t.log_hours(s["id"], 1)
        self.assertEqual(self.t.get(s["id"])["status"], "In Progress")
        self.t.log_hours(s["id"], 1)
        self.assertEqual(self.t.get(s["id"])["status"], "Completed")

    def test_persistence_and_filter(self):
        self.t.add("Python", "Programming", "Beginner", 10)
        self.t.add("Piano", "Music", "Beginner", 10)
        again = SkillTracker(self.path)
        self.assertEqual(len(again.skills), 2)
        self.assertEqual(len(again.filter(category="music")), 1)
        self.assertEqual(len(again.filter(keyword="pyth")), 1)

    def test_summary_and_exports(self):
        s = self.t.add("Python", "Programming", "Beginner", 10)
        self.t.log_hours(s["id"], 5)
        data = analytics.summarize(self.t.skills)
        self.assertEqual(data["total_hours"], 5)
        csv_path = exporter.export_csv(self.t.skills, os.path.join(self.dir, "a.csv"))
        pdf_path = exporter.export_pdf(self.t.skills, os.path.join(self.dir, "a.pdf"))
        self.assertTrue(os.path.getsize(csv_path) > 0)
        self.assertTrue(open(pdf_path, "rb").read().startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
