# Phased Build Plan

Tick boxes as you complete and **verify** each. Commit after each task.

## Human-only steps (agent: stop and ask for these; do not fake them)
1. Create a GitHub repo (private is fine; add judges later) and give the agent push access or the URL.
2. Create a hosting account (default: Render) and a managed Postgres database; confirm the provider's current free-tier limits (sleep behaviour, DB expiry) or approve a paid plan for the judging window.
3. Set production env vars on the host: `SECRET_KEY`, `DATABASE_URL`, `DEBUG=False`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`. Never paste them into the repo.
4. Approve the test account email + password for judges.
5. Provide judges' GitHub usernames (if private repo) and the submission deadline/method.

## Phase 0 — Setup
- [ ] Init repo, venv, Django project (`config`), apps `accounts` and `todos`; pin `requirements.txt`
- [ ] **Custom email User model first**, before the first migration; `AUTH_USER_MODEL` set
- [ ] Settings read from env (`django-environ`); safe defaults (`DEBUG` False unless set); `.env.example`; `.gitignore` (`.env`, `db.sqlite3`, `staticfiles/`)
- [ ] `/healthz` route; WhiteNoise + gunicorn configured

## Phase 1 — Walking skeleton, DEPLOYED (before features)
- [ ] Deploy to host with Postgres; migrations + collectstatic in build; env vars set
- [ ] HTTPS settings enabled; confirm no redirect loop; `check --deploy` run
- [ ] **Checkpoint:** live HTTPS URL loads and `/healthz` returns ok. Record URL in README.

## Phase 2 — Authentication (A1–A5)
- [ ] Signup (email + password + confirm?), login, POST logout; friendly inline errors for empty, invalid email, short password, duplicate account, wrong credentials
- [ ] Default-deny login middleware; signed-in users skip `/login` and `/signup`
- [ ] Session persists across refresh; `SESSION_COOKIE_AGE` set
- [ ] Tests: signup/login/logout, duplicate, wrong password, signed-out redirect for every URL
- [ ] **Checkpoint:** QA "Auth" section on the live URL

## Phase 3 — Lists (L1–L4)
- [ ] `/lists/` overview with open counts, create form, empty state
- [ ] Rename; delete with confirmation step
- [ ] Tests: create/rename/delete, name validation, only own lists listed

## Phase 4 — Items (I1–I6)
- [ ] `/lists/<id>/`: add, edit text, toggle done/not-done, delete
- [ ] Done styling (strikethrough + muted + sorted below; not colour-only); open count correct after each change and on overview
- [ ] 404 for lists/items that don't exist or aren't yours
- [ ] Tests: item CRUD, toggle both ways, open count

## Phase 5 — Security hardening & isolation tests (D1–D3, T3–T5)
- [ ] Every view uses the ownership helpers; grep for bare `.objects.get(pk=` / `get_object_or_404(` without owner scoping
- [ ] **`todos/tests/test_isolation.py`**: users A and B; B attempting view/rename/delete A's list, add item to A's list, edit/toggle/delete A's item → all 404 and A's data unchanged; unauthenticated POSTs → redirect to login and change nothing; missing CSRF token → 403
- [ ] No `csrf_exempt`, `|safe`, `mark_safe`, hardcoded `SECRET_KEY`, or committed `.env`/`db.sqlite3` (scan `git log -p` too)
- [ ] `python manage.py check --deploy` clean on production settings

## Phase 6 — Responsive & UX polish (T6, T7)
- [ ] Test at 360 / 768 / 1280 px; fix overflow, tap targets ≥ 40px, focus styles
- [ ] Unaided first-time-user walkthrough; fix friction
- [ ] Loading/disabled states on submit, inline errors, empty states

## Phase 7 — Production verification & deliverables (X1–X4, T1–T2, T8)
- [ ] Redeploy; run FULL `QA_CHECKLIST.md` on the live URL
- [ ] `seed_demo` run against production; test account verified from a second browser
- [ ] Uptime mitigation in place (always-on instance or `/healthz` pinger); DB confirmed durable for judging window
- [ ] README finished from `docs/README_TEMPLATE.md`; followed on a clean clone (T8)
- [ ] `docs/SUBMISSION_CHECKLIST.md` complete

## Phase 8 — Stretch (ONLY if Phase 7 is fully green)
Order: dark mode → filter All/Open/Done + clear completed → a11y → CI (run `manage.py test` on push) → due dates → drag reorder. Re-run core QA after each.
