# JobTrack

A Django-based job application tracker for organizing roles, following application progress, keeping interview notes, and reviewing search activity.

## Features

- Account signup, login, and logout
- Private dashboard with application, interview, selection, and response-rate stats
- Application add, edit, delete, search, and status filtering
- Interview scheduling and notes
- Profile details and job-search preferences
- Responsive dashboard chart and upcoming interview list

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000 and create an account. The project uses SQLite by default for local development.

To use MySQL, install the `mysqlclient` driver and set `DB_ENGINE=mysql`,
`DB_NAME`, `DB_USER`, and `DB_PASSWORD`. Optionally set `DB_HOST` and `DB_PORT`,
then run the migrations against that database.

Before deploying, set a unique `SECRET_KEY`, turn off `DEBUG`, configure allowed hosts, and choose a production database and static-file hosting setup in `jobtracker/settings.py`.
