import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import build_readme

ROOT = Path(__file__).resolve().parents[1]


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = json.loads((ROOT / "data/prompts.json").read_text())

    def test_record_rules(self):
        self.assertEqual({entry["category"] for entry in self.entries}, set(build_readme.CATEGORIES))
        build_readme.validate_entries([dict(self.entries[0], aspect_ratio="5:4")])
        for entry in self.entries:
            with self.subTest(entry=entry["id"]):
                self.assertEqual(set(entry), {"id", "title", "model", "category", "mode", "aspect_ratio", "language", "prompt", "creator", "post_url", "date_added", "preview", "preview_model"})
                self.assertEqual(entry["model"], "Qwen Image 3.5")
                self.assertEqual(entry["mode"], "text" if entry["category"] in build_readme.CATEGORIES[:7] else "edit")
                self.assertEqual((ROOT / "data/prompts" / f"{entry['id']}.txt").read_text(), entry["prompt"] + "\n")
                if entry["creator"] == "Freebeat original":
                    self.assertEqual(entry["post_url"], "")
                else:
                    self.assertTrue(entry["post_url"].startswith("https://"))

    def test_every_picture_link_points_at_a_file(self):
        for path, content in build_readme.render_all(self.entries).items():
            for source in re.findall(r'<img src="([^"]+)"', content):
                self.assertTrue((path.parent / source).is_file(), f"{path.name}: {source}")

    def test_preview_and_preview_model_are_together(self):
        for entry in self.entries:
            self.assertEqual(bool(entry["preview"]), bool(entry["preview_model"]), entry["id"])
        bad = dict(self.entries[0], preview="previews/example.jpg", preview_model="")
        with self.assertRaises(ValueError):
            build_readme.validate_entries([bad])
        bad_path = dict(self.entries[0], preview="example.jpg", preview_model="Other model")
        with self.assertRaises(ValueError):
            build_readme.validate_entries([bad_path])

    def test_generated_pages_counts_and_caption(self):
        pages = build_readme.render_all(self.entries)
        self.assertEqual(sum(path.name.startswith("README") for path in pages), 9)
        for path, content in pages.items():
            self.assertEqual(path.read_text(), content, path.name)
        preview = dict(self.entries[0], preview="previews/example.jpg", preview_model="Other model")
        for language, labels in build_readme.LANGUAGES.items():
            rendered = build_readme.render_readme(language, [preview])
            self.assertIn(f"{labels['preview']} Other model", rendered)
            self.assertIn('width="320"', rendered)
        for language in build_readme.LANGUAGES:
            rendered = build_readme.render_readme(language, self.entries)
            for category in build_readme.CATEGORIES:
                self.assertIn(f"({sum(e['category'] == category for e in self.entries)})", rendered)

    def test_stale_prompt_files_are_removed(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            stale = directory / "stale.txt"
            stale.write_text("old\n")
            expected = directory / "kept.txt"
            entries = [dict(self.entries[0], id="kept")]
            expected.write_text(entries[0]["prompt"] + "\n")
            with patch.object(build_readme, "ROOT", directory):
                with patch.object(build_readme, "DATA_PATH", directory / "data/prompts.json"):
                    (directory / "data/prompts").mkdir(parents=True)
                    stale.rename(directory / "data/prompts/stale.txt")
                    expected.rename(directory / "data/prompts/kept.txt")
                    self.assertEqual(build_readme.prompt_files(entries, check=True), ["data/prompts/stale.txt"])
                    build_readme.prompt_files(entries)
                    self.assertFalse((directory / "data/prompts/stale.txt").exists())
                    self.assertEqual((directory / "data/prompts/kept.txt").read_text(), entries[0]["prompt"] + "\n")


if __name__ == "__main__":
    unittest.main()
