import os
import random
import sqlite3
from pathlib import Path

from flask import Flask, flash, g, redirect, render_template, request, url_for


MOODS = {
    "outside": {"label": "Get outside", "icon": "✳"},
    "curious": {"label": "Get curious", "icon": "◎"},
    "together": {"label": "Feel connected", "icon": "↗"},
}

IDEAS = [
    {
        "id": 1,
        "mood": "outside",
        "category": "A change of scenery",
        "title": "Take the long way to nowhere.",
        "description": "Pick a direction you rarely walk. Follow it for 15 minutes, then stop somewhere new and notice one detail you would normally miss.",
        "duration": "20 min",
        "place": "Out in the world",
        "symbol": "↗",
    },
    {
        "id": 2,
        "mood": "outside",
        "category": "A tiny field study",
        "title": "Find a pocket-sized wild.",
        "description": "Look for one small thing growing where it shouldn’t: a crack in the pavement, a wall, a forgotten corner. Give it your full attention.",
        "duration": "15 min",
        "place": "Somewhere green",
        "symbol": "❋",
    },
    {
        "id": 3,
        "mood": "outside",
        "category": "Look up",
        "title": "Go on a cloud safari.",
        "description": "Find a patch of sky and give the clouds names based on what they look like. Stay until one changes shape.",
        "duration": "10 min",
        "place": "Under open sky",
        "symbol": "☁",
    },
    {
        "id": 4,
        "mood": "curious",
        "category": "A new perspective",
        "title": "Borrow someone else’s eyes.",
        "description": "At a bookshop or library, choose a book by a cover you’d normally walk past. Read just the first page. Let it take you somewhere.",
        "duration": "15 min",
        "place": "Bookshop or library",
        "symbol": "⌘",
    },
    {
        "id": 5,
        "mood": "curious",
        "category": "Museum of ordinary things",
        "title": "Make an exhibit of one.",
        "description": "Choose an everyday object nearby. Study its shape, marks, and history like it belongs in a museum. Give the exhibit a dramatic title.",
        "duration": "10 min",
        "place": "Right where you are",
        "symbol": "◉",
    },
    {
        "id": 6,
        "mood": "curious",
        "category": "A different frequency",
        "title": "Listen to a place you know.",
        "description": "Sit somewhere familiar for five minutes with your eyes closed. Count how many distinct sounds you can hear. Which one surprised you?",
        "duration": "10 min",
        "place": "Somewhere familiar",
        "symbol": "♫",
    },
    {
        "id": 7,
        "mood": "together",
        "category": "A message, but make it analog",
        "title": "Send a postcard from today.",
        "description": "Take a photo of a small moment from your day and send it to someone with one sentence about why it made you think of them.",
        "duration": "5 min",
        "place": "From wherever you are",
        "symbol": "✳",
    },
    {
        "id": 8,
        "mood": "together",
        "category": "Trade a little wonder",
        "title": "Ask for someone’s tiny joy.",
        "description": "Ask a friend what small, oddly specific thing has made them happy lately. Listen closely, then share yours.",
        "duration": "10 min",
        "place": "With someone you like",
        "symbol": "♡",
    },
    {
        "id": 9,
        "mood": "together",
        "category": "Make an ordinary day a story",
        "title": "Build a two-person soundtrack.",
        "description": "Trade one song each with someone. Listen at the same time and tell each other the scene you imagine the song belongs in.",
        "duration": "15 min",
        "place": "Together, anywhere",
        "symbol": "♫",
    },
]
IDEAS_BY_ID = {idea["id"]: idea for idea in IDEAS}


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "local-development-key"),
        DATABASE=str(Path(app.instance_path) / "elsewhere.sqlite3"),
    )
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_error=None):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    with app.app_context():
        get_db().execute(
            """
            CREATE TABLE IF NOT EXISTS saved_ideas (
                idea_id INTEGER PRIMARY KEY,
                saved_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        get_db().commit()

    @app.get("/")
    def index():
        requested_mood = request.args.get("mood", "curious")
        mood = requested_mood if requested_mood in MOODS else "curious"
        candidates = [idea for idea in IDEAS if idea["mood"] == mood]
        requested_id = request.args.get("idea", type=int)
        idea = IDEAS_BY_ID.get(requested_id) if requested_id else None
        if idea is None or idea["mood"] != mood:
            idea = random.choice(candidates)

        saved_rows = get_db().execute(
            "SELECT idea_id FROM saved_ideas ORDER BY saved_at DESC, idea_id DESC"
        ).fetchall()
        saved_ideas = [
            IDEAS_BY_ID[row["idea_id"]]
            for row in saved_rows
            if row["idea_id"] in IDEAS_BY_ID
        ]
        saved_ids = {saved_idea["id"] for saved_idea in saved_ideas}

        return render_template(
            "index.html",
            idea=idea,
            moods=MOODS,
            selected_mood=mood,
            saved_ideas=saved_ideas,
            saved_ids=saved_ids,
        )

    @app.post("/discover")
    def discover():
        mood = request.form.get("mood", "curious")
        if mood not in MOODS:
            mood = "curious"
        idea = random.choice([item for item in IDEAS if item["mood"] == mood])
        return redirect(url_for("index", mood=mood, idea=idea["id"]))

    @app.post("/save/<int:idea_id>")
    def save_idea(idea_id):
        idea = IDEAS_BY_ID.get(idea_id)
        if idea is None:
            return "Idea not found", 404

        db = get_db()
        db.execute(
            "INSERT OR IGNORE INTO saved_ideas (idea_id) VALUES (?)", (idea_id,)
        )
        db.commit()
        flash("Saved to your pocket.")
        return redirect(url_for("index", mood=idea["mood"], idea=idea_id))

    @app.post("/remove/<int:idea_id>")
    def remove_idea(idea_id):
        db = get_db()
        db.execute("DELETE FROM saved_ideas WHERE idea_id = ?", (idea_id,))
        db.commit()
        return redirect(url_for("index"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run()
