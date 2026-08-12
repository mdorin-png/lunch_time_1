# Lunch Time Flask App

Windows-friendly Flask + SQLite lunch reservation app.

## Run

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

The app creates `lunch.db` automatically.

## Important

This version fixes the bookings page by explicitly selecting the `id` column and using dictionary-style access in the Jinja template. It also disables Flask's development reloader to avoid the Windows `WinError 10038` issue.
