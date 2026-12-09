import sqlite3
import tempfile
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from app import IDEAS, create_app


class ElsewhereTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Path(self.temp_dir.name) / "test.sqlite3"
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-key",
                "DATABASE": str(self.database),
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_homepage_shows_adventure_and_mood_choices(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Get a little", response.data)
        self.assertIn(b"Get outside", response.data)
        self.assertIn(b"Get curious", response.data)
        self.assertNotIn(b"My Task List", response.data)

    def test_discover_returns_an_idea_for_selected_mood(self):
        response = self.client.post("/discover", data={"mood": "together"})

        self.assertEqual(response.status_code, 302)
        query = parse_qs(urlparse(response.location).query)
        self.assertEqual(query["mood"], ["together"])
        idea_id = int(query["idea"][0])
        self.assertEqual(
            next(idea["mood"] for idea in IDEAS if idea["id"] == idea_id),
            "together",
        )

    def test_saved_idea_persists_and_can_be_removed(self):
        response = self.client.post("/save/4", follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Borrow someone else", response.data)
        self.assertIn(b"Tucked into your pocket", response.data)

        self.client.post("/save/4")
        db = sqlite3.connect(self.database)
        try:
            saved_count = db.execute(
                "SELECT COUNT(*) FROM saved_ideas"
            ).fetchone()[0]
        finally:
            db.close()
        self.assertEqual(saved_count, 1)

        response = self.client.post("/remove/4", follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Keep the little ideas", response.data)

    def test_invalid_idea_cannot_be_saved(self):
        response = self.client.post("/save/999")

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
