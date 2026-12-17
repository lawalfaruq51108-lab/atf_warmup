# Architecture & Decisions

## Chosen stack (Python backend)
| Layer | Choice | Why |
|---|---|---|
| Language/framework | **Python 3.12 + Django 5.x** | Batteries included: auth, sessions, password hashing, CSRF, ORM, migrations, templates, test runner. Least custom security code to get wrong |
| Frontend | **Django templates (server-rendered) + plain CSS + minimal vanilla JS** | No build step, works on any phone, easy to keep accessible. HTMX is optional, vendored locally if used |
| Database | **PostgreSQL in production**; **SQLite locally** (default when `DATABASE_URL` is unset) | Easy for a developer to run locally; production-grade on the live URL |
| Auth | Django built-in auth, custom **email-based User** model, DB-backed sessions | Passwords hashed (PBKDF2 default; argon2 optional) |
| App server | **gunicorn** + **WhiteNoise** for static files | Standard, no extra infra |
| Config | `dj-database-url`, `django-environ` (or `python-decouple`) | 12-factor env config, secrets out of repo |
| Tests | Django `TestCase` (or `pytest-django`) | Isolation + CRUD proof; reusable for CI stretch |
| Hosting | **Render** (web service) + managed Postgres (Render, Neon or Railway). Alternatives: Railway, Fly.io, PythonAnywhere | Auto-HTTPS, git-deploy. **Check current free-tier terms before choosing** (see gotchas) |

If you prefer an API-style backend, FastAPI is an acceptable alternative, but then you must build session/token auth, CSRF strategy and password hashing yourself. Do not choose it unless there is a written reason in the README.

## Suggested layout
```
manage.py
config/            settings.py, urls.py, wsgi.py
accounts/          custom User (email login), signup/login forms+views, tests
todos/             models.py, views.py, forms.py, urls.py, tests/, management/commands/seed_demo.py
templates/         base.html, registration/login.html, signup.html, todos/*.html
static/            styles.css (mobile-first), optional small JS
requirements.txt   pinned versions
.env.example       placeholders only
.gitignore         .env, db.sqlite3, __pycache__, staticfiles/
README.md
```

## Data model
```python
# accounts/models.py  — create BEFORE the first migration (changing User later is painful)
class User(AbstractUser):
    username = None
    email = models.EmailField(unique=True)       # store lowercased
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = UserManager()                      # small custom manager: create_user/create_superuser by email
# settings: AUTH_USER_MODEL = "accounts.User"

# todos/models.py
class TodoList(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)   # non-guessable (defence in depth only)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="lists")
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

class Item(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    todo_list = models.ForeignKey(TodoList, on_delete=models.CASCADE, related_name="items")
    text = models.CharField(max_length=500)
    done = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["done", "created_at"]     # open items first, done items below
```
Strip and validate `name`/`text` (non-empty after trim) in forms. **Open count** is computed, never stored:
```python
TodoList.objects.filter(owner=user).annotate(open_count=Count("items", filter=Q(items__done=False)))
```

## Ownership pattern (this IS the authorization layer — requirement D3)
Every read/write goes through user-scoped lookups. Never `Item.objects.get(pk=pk)`.
```python
def get_owned_list(request, pk):  return get_object_or_404(TodoList, pk=pk, owner=request.user)
def get_owned_item(request, pk):  return get_object_or_404(Item, pk=pk, todo_list__owner=request.user)
# creating an item: first get_owned_list(request, list_pk), THEN create with todo_list=that list
# list overview: TodoList.objects.filter(owner=request.user)
```
Other users' objects return **404** (don't leak existence). Consider a custom `QuerySet.for_user(user)` so the safe path is the easy path.

## Routes (all mutations are POST + CSRF, then redirect)
| Route | Method | Notes |
|---|---|---|
| `/signup/`, `/login/` | GET/POST | public |
| `/logout/` | POST | public-safe |
| `/healthz` | GET | public, returns `ok` (for uptime pings) |
| `/` | GET | redirect to `/lists/` |
| `/lists/` | GET | my lists + open counts + create form |
| `/lists/new/` | POST | create |
| `/lists/<uuid>/` | GET | items for one list (404 if not mine) |
| `/lists/<uuid>/rename/` | POST | |
| `/lists/<uuid>/delete/` | GET → confirm page, POST → delete | confirmation step required; confirm page works without JS |
| `/lists/<uuid>/items/add/` | POST | |
| `/items/<uuid>/edit/`, `/toggle/`, `/delete/` | POST | ownership via `todo_list__owner` |

## Security model
1. **Passwords:** Django hashers only. Enable `AUTH_PASSWORD_VALIDATORS` (min length 8). Never log credentials.
2. **Default-deny access:** use Django's `LoginRequiredMiddleware` (Django ≥ 5.1) so every view requires login unless explicitly marked `@login_not_required` (login, signup, healthz, static). If on an older version, use `@login_required`/`LoginRequiredMixin` on every view **and** add a test that walks all URLs signed-out. `LOGIN_URL="/login/"`, `LOGIN_REDIRECT_URL="/lists/"`.
3. **CSRF:** keep `CsrfViewMiddleware` on; `{% csrf_token %}` in every form; no `@csrf_exempt` anywhere.
4. **XSS:** rely on template autoescaping; never use `|safe` or `mark_safe` on user text.
5. **Sessions/cookies (production):** `SESSION_COOKIE_SECURE=True`, `CSRF_COOKIE_SECURE=True`, `SESSION_COOKIE_HTTPONLY=True`, `SESSION_COOKIE_AGE` explicit (e.g. 14 days), `SESSION_COOKIE_SAMESITE="Lax"`.
6. **HTTPS:** `SECURE_SSL_REDIRECT=True`, `SECURE_PROXY_SSL_HEADER=("HTTP_X_FORWARDED_PROTO","https")` (behind the host's proxy), `SECURE_HSTS_SECONDS` set (start modest, e.g. 3600, raise after verifying), `X_FRAME_OPTIONS="DENY"`.
7. **Config:** `SECRET_KEY`, `DATABASE_URL`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` come from env. `DEBUG` defaults to **False**. The app must refuse to start in production without a `SECRET_KEY`. `python manage.py check --deploy` must be clean (or each warning justified in README).
8. **Auth errors:** login errors are generic ("Incorrect email or password"). Signup shows a duplicate-account error, as the brief requires. Lowercase and strip emails. Optional hardening: login throttling (e.g. django-axes) as stretch.
9. **Secrets hygiene:** `.gitignore` covers `.env`, `db.sqlite3`, `staticfiles/`. Only `.env.example` is committed.

## Deployment (Render example; adapt to the chosen host)
- Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
- Start command: `gunicorn config.wsgi --log-file -`
- Env vars: `SECRET_KEY` (generated), `DATABASE_URL` (Postgres connection string), `DEBUG=False`, `ALLOWED_HOSTS=<your-domain>`, `CSRF_TRUSTED_ORIGINS=https://<your-domain>`, `PYTHON_VERSION` if the host needs it.
- Optional: commit a `render.yaml` / `Procfile` so deploys are reproducible.
- Seed the judges' account with `python manage.py seed_demo` (idempotent: creates user + ≥2 lists with mixed done/open items; password from env var `DEMO_PASSWORD` or an approved value).

## Uptime & deployment gotchas (read before deploying)
- **Cold starts:** free web tiers often sleep after inactivity, so a judge's first request may take a long time or time out. Use an always-on paid instance for the judging window, or add an external uptime pinger hitting `/healthz` every few minutes. Verify the host's current policy.
- **Database lifespan:** some free Postgres tiers expire or are deleted after a period (or pause when idle). **Verify the current terms of the chosen database provider** and pick one that will survive the judging period; check it's still alive on submission day.
- **`ALLOWED_HOSTS` / `CSRF_TRUSTED_ORIGINS`:** if these don't include the production domain, you get 400 errors or "CSRF verification failed" on login. Test sign-up and login on the live URL, not just the home page.
- **Migrations & static files:** ensure migrations run on each deploy and `collectstatic` runs, or the live app shows an unstyled page / 500s.
- **Behind a proxy:** without `SECURE_PROXY_SSL_HEADER`, `SECURE_SSL_REDIRECT` causes an infinite redirect loop.
- **SQLite on the host is not acceptable** (ephemeral disk loses data). Production must use Postgres.

## Local development (must be documented in the README)
```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # defaults work: SQLite, DEBUG=True
python manage.py migrate
python manage.py seed_demo      # optional demo data
python manage.py runserver
python manage.py test           # run the test suite
```
