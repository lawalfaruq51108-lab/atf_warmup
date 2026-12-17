# To-Do List — Django

**Live app:** _pending deployment — add the HTTPS URL here_
**Test account:** _pending — add approved email + password here_ (has sample lists with done and open items)

## What was built

A small to-do list web app with user accounts. A user can sign up, log in/out, create/rename/delete lists (with a confirmation step), and add/edit/complete/delete items. Each list shows its live open-item count. All data is stored server-side and every list/item query is scoped to the signed-in user.

## Stack & hosting

- Python 3.12, Django 5.2 (server-rendered templates, plain CSS, no JS build step)
- PostgreSQL in production; SQLite locally when `DATABASE_URL` is unset
- gunicorn + WhiteNoise (static files)
- Configuration via environment variables (`django-environ`), `dj-database-url`
- Hosting: _pending (Render + managed PostgreSQL planned)_ over HTTPS

## How security works

- Passwords are hashed by Django (`pbkdf2_` by default); plaintext is never stored or logged. Min length 8 plus Django's other built-in validators.
- **Default-deny access:** `LoginRequiredMiddleware` requires login on every route except `/signup/`, `/login/`, `/logout/` and `/healthz`, which are explicitly marked `login_not_required`. Every mutation is also decorated with `@login_required`.
- **Ownership is the authorization layer:** all list/item reads and writes go through `TodoList.objects.for_user(user)` / `Item.objects.for_user(user)` and the `get_owned_list` / `get_owned_item` helpers in `todos/ownership.py`. There is no bare lookup by primary key. Another user's object returns **404**. Proof: `todos/tests/test_isolation.py` (47 tests total).
- CSRF middleware is on, every form includes `{% csrf_token %}`, and there are no `csrf_exempt` views.
- Template autoescaping is relied upon for user text; no `|safe` / `mark_safe`.
- Secrets come from the environment. Only `.env.example` is committed; `.env`, `db.sqlite3` and `staticfiles/` are gitignored.
- Production: `DEBUG=False`, HTTPS redirect, secure + HttpOnly cookies, HSTS, `X_FRAME_OPTIONS=DENY`, referrer policy, proxy SSL header. `manage.py check --deploy` is clean under production settings.

## Run locally

Prerequisites: Python 3.12+.

```
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                 # safe defaults: SQLite, DEBUG=True
python manage.py migrate
python manage.py seed_demo           # optional sample data
python manage.py runserver           # http://127.0.0.1:8000
python manage.py test                # 47 tests, includes cross-user isolation
```

The dev `.env` is ignored by git. `DEBUG` defaults to **False** when unset; with `DEBUG=False` the app refuses to start without `SECRET_KEY` and `DATABASE_URL`.

## Deployment notes

- Build: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
- Start: `gunicorn config.wsgi --log-file -` (see `Procfile`)
- Required host env vars: `SECRET_KEY`, `DATABASE_URL`, `DEBUG=False`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`
- Optional: `SECURE_SSL_REDIRECT` (default True), `SECURE_HSTS_SECONDS` (default 3600), `SESSION_COOKIE_AGE`, `DEMO_EMAIL`, `DEMO_PASSWORD`
- After deploying, seed the judges' account with `python manage.py seed_demo`. If `DEMO_PASSWORD` is unset, a random password is generated and printed once (it is never committed).
- Behind the host's reverse proxy, `SECURE_PROXY_SSL_HEADER` is set so `SECURE_SSL_REDIRECT` does not loop.

## Decisions & assumptions

- Email is the login identifier; there is no username. Emails are trimmed and lowercased, so signup duplicate detection and login are case-insensitive.
- No email verification gate, so a first-time user can sign up, create a list and tick an item immediately.
- The open-item count is computed with a `Count` annotation, never stored, so it is always current.
- The Django admin site is intentionally not installed: it adds surface area and conflicts with default-deny routing. Demo/sample data is created with `manage.py seed_demo` instead.
- Logout is POST-only (CSRF-protected). List deletion uses a no-JavaScript confirmation page.
- `/` and `/lists/` both render the overview; `/lists/` is the canonical post-login destination.

## Known issues / limitations

- Hosting, the public HTTPS URL, the approved test-account credentials and the judging deadline are still to be provided by the project owner. See `docs/TASKS.md` "Human-only steps".
- On free hosting tiers the web service may sleep after inactivity (cold start) and some free Postgres tiers expire; use an always-on instance or a `/healthz` pinger and confirm database durability for the judging window.
- HSTS starts at 3600s and can be raised once HTTPS is confirmed stable.

## Stretch goals implemented

- None yet (all required IDs are done first).
