# Elsewhere

Elsewhere is a small Flask app for finding a tiny change of scene. Choose a mood to get a curated micro-adventure, then save the ones you want to revisit in your pocket. Saved ideas are stored locally in SQLite.

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser. The SQLite database is created automatically in the `instance` folder.

For deployment, set `SECRET_KEY` to a unique, private value.

## Run tests

```powershell
python -m unittest discover -s tests
```
