# Badminton Score Tracker

A production-ready Django application for managing badminton players, matches, leaderboards, history, and reports with separate Admin and Player experiences.

## Features

- Custom user model with Admin and Player roles.
- Role-based dashboards and URL protection.
- Player CRUD with active/inactive management and search.
- Match CRUD with validation, automatic winner assignment, singles and doubles support.
- Daily, weekly, monthly, and all-time leaderboards.
- Player statistics, winning streaks, rankings, match history, and profile page.
- CSV and PDF report export.
- Responsive Bootstrap 5 UI with dark mode and Chart.js dashboards.
- Lightweight JSON API endpoints at `/api/stats/` and `/api/matches/`.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

Superusers are automatically assigned the Admin role. Admin users land on `/admin/`; player users land on `/player/`.

## Sample Data

After migrating, load the optional fixture:

```bash
python manage.py loaddata fixtures/sample_data.json
```

The sample player accounts use password `PlayerPass123!`.
