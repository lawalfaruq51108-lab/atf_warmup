# QA Checklist — run against the LIVE URL

Use a private/incognito window for each "fresh" user. Record pass/fail + date. Any fail = not done.

## Auth
- [ ] Sign up with new email → lands signed in on `/lists/`
- [ ] Sign up again with same email (also with different capitalisation) → clear duplicate error
- [ ] Empty fields / invalid email / short password → clear inline errors
- [ ] Wrong password → generic "incorrect email or password" error
- [ ] Empty login fields → clear error
- [ ] Refresh and reopen tab → still signed in
- [ ] Log out → redirected to `/login/`; Back button does not reveal list data
- [ ] Signed out: open `/lists/` and `/lists/<real-id>/` directly → redirect to `/login/`, no data flash
- [ ] Login and signup both work on the live domain (no "CSRF verification failed" / 400)

## Lists
- [ ] Create list; empty/whitespace name rejected
- [ ] Rename list; persists after refresh
- [ ] Delete list → confirmation step shown; cancel keeps it; confirm deletes it and its items
- [ ] Open count correct on overview

## Items
- [ ] Add item; empty rejected
- [ ] Edit text; persists after refresh
- [ ] Toggle done → visibly different (not colour-only); toggle back
- [ ] Delete item
- [ ] Open count updates after add / toggle / delete

## Data & isolation (D1–D3)
- [ ] Same user in a second browser/device sees same data
- [ ] `python manage.py test` passes locally, including `test_isolation.py`
- [ ] Live, with two accounts A and B (separate browser profiles):
  - [ ] B opens A's list URL → 404
  - [ ] B's `/lists/` shows none of A's lists
  - [ ] B submits a POST to A's rename/delete/add-item/edit/toggle/delete URL (with B's valid session + CSRF token, e.g. via devtools "copy as curl") → 404, A's data unchanged
  - [ ] Unauthenticated POST to any mutation URL → redirected to login, nothing changed
  - [ ] POST without CSRF token → 403

## Security & technical
- [ ] `http://` URL redirects to `https://`; no redirect loop
- [ ] `DEBUG=False` in production: a bad URL shows a plain 404, a forced error shows no stack trace
- [ ] `python manage.py check --deploy` clean (or justified)
- [ ] No secrets in repo: grep for `SECRET_KEY =` literals, `DATABASE_URL=postgres`, `.env`, `db.sqlite3`; scan `git log -p`
- [ ] Only `.env.example` committed
- [ ] Passwords stored hashed (inspect a user row: starts with `pbkdf2_` / `argon2`)
- [ ] No `|safe`/`mark_safe` on user text; `<script>alert(1)</script>` as item/list name is displayed as text
- [ ] Cookies flagged `Secure` and `HttpOnly` (devtools → Application → Cookies)

## Responsive & usability
- [ ] 360px: no horizontal scroll, tappable buttons, forms usable
- [ ] 768px and 1280px look correct
- [ ] Someone unfamiliar can sign up → create list → tick item unaided

## Reproducibility & deliverables
- [ ] Fresh clone + README steps → app runs locally (`migrate`, `runserver`, `test` all work)
- [ ] Test account logs in on live URL, shows ≥1 list with both done and open items
- [ ] Hosting not asleep / DB durable for the judging window; uptime mitigation in place
- [ ] Live URL, repo link, README, test credentials ready
