# <App Name> — To-Do List

**Live app:** https://<your-app>.onrender.com
**Test account:** `<email>` / `<password>` (has sample lists with done and open items)

## What was built
A to-do list web app with user accounts. Users can sign up, log in/out, create/rename/delete lists (with delete confirmation), and add/edit/complete/delete items. Each list shows its open-item count. Data is stored in PostgreSQL and isolated per user.

## Stack & hosting
- Python 3.12, Django 5.x (server-rendered templates, plain CSS)
- PostgreSQL (production), SQLite (local default)
- gunicorn + WhiteNoise
- Hosted on <Render/Railway/...> over HTTPS; database on <provider>

## How security works
- Django auth hashes passwords (PBKDF2); plaintext is never stored.
- Every list/item query is scoped to the logged-in user; other users' objects return 404. Covered by automated isolation tests (`todos/tests/test_isolation.py`).
- CSRF protection on all POSTs; templates autoescape user text.
- Secrets come from environment variables; only `.env.example` is committed.
- Production: `DEBUG=False`, HTTPS redirect, secure cookies, HSTS.

## Run locally
Prerequisites: Python 3.12+.
```
git clone <repo-url> && cd <repo>
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_demo      # optional demo data
python manage.py runserver      # http://127.0.0.1:8000
python manage.py test           # run tests
```

## Deployment notes
- Build: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
- Start: `gunicorn config.wsgi`
- Required env vars: `SECRET_KEY`, `DATABASE_URL`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`

## Decisions & assumptions
- <e.g., email is the login identifier; no email verification so new users can start immediately>
- <e.g., open count computed by query, not stored>

## Known issues / limitations
- <be honest; list anything incomplete, e.g. cold-start delay on free tier>

## Stretch goals implemented
- <none / list>
