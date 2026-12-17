# Requirements Checklist

Every ID is **required** unless marked STRETCH. "Pass" means verified **on the live URL**, not locally. Tick the box only after verification.

## Authentication
- [ ] **A1** Sign up with email + password (password min length enforced, e.g. 8).
  - *Accept:* new email creates an account and the user lands in the app signed in (no email-verification gate that blocks first use).
- [ ] **A2** Log in and log out.
  - *Accept:* logout clears the session; back button does not reveal data.
- [ ] **A3** Session persists across refresh until logout/expiry.
  - *Accept:* hard refresh and closing/reopening the tab keeps the user signed in.
- [ ] **A4** Signed-out visitors cannot see or reach list data.
  - *Accept:* visiting `/`, `/lists/<id>` or any API route while signed out redirects to `/login`; unauthenticated POSTs are rejected and change nothing. No data flashes before redirect.
- [ ] **A5** Clear errors for: wrong credentials, duplicate account, empty fields (also invalid email, short password).
  - *Accept:* human-readable message shown inline, no raw error codes, no stack traces. Login errors do not reveal whether the email exists.

## Lists
- [ ] **L1** Create a list with a name (empty/whitespace name rejected with message).
- [ ] **L2** Rename a list.
- [ ] **L3** Delete a list **with a confirmation step** (modal/dialog, not just a click). Deleting removes its items.
- [ ] **L4** See all of own lists, only own lists.
  - *Accept:* two accounts each see only their own.

## Items
- [ ] **I1** Add an item to a list (empty text rejected).
- [ ] **I2** Edit an item's text.
- [ ] **I3** Mark done and mark not-done again.
- [ ] **I4** Done items are visibly different (strikethrough + muted style, and/or moved below open items). Do not rely on colour alone.
- [ ] **I5** Delete an item.
- [ ] **I6** Each list shows its open-item count (visible on the list overview and inside the list); updates immediately on change.

## Data
- [ ] **D1** All data stored server-side (database).
- [ ] **D2** Same lists/items visible when logging in from another browser/device.
- [ ] **D3** One user can never read or change another user's data, including via URL editing or crafted API requests.
  - *Accept:* with User B's session, requesting User A's list/item ID returns 404/403/empty and **cannot** update/delete it. Verified with real requests and by automated tests, not just UI. Also cannot insert an item into A's list.

## Deployment & technical
- [ ] **T1** Live on public HTTPS URL, opens without installing anything, no login wall before the login page itself.
- [ ] **T2** Stays up through the judging period (see ARCHITECTURE "Uptime gotchas").
- [ ] **T3** No plaintext passwords stored.
- [ ] **T4** No secrets in repo or git history; `.env.example` present with placeholders.
- [ ] **T5** HTTP redirects to HTTPS (or is not served).
- [ ] **T6** Responsive: usable at 360px, 768px and desktop; no horizontal scroll; tap targets ≥ 40px.
- [ ] **T7** First-time usability: new user can sign up → create list → tick item with no instructions.
- [ ] **T8** Reproducible local run following the README on a clean clone.

## Deliverables
- [ ] **X1** Live URL
- [ ] **X2** Repo link (shared with judges if private)
- [ ] **X3** README (what was built, stack + hosting, run locally, known issues)
- [ ] **X4** Test account (email + password) with ≥1 list and a mix of done + open items, verified working on live URL

## Stretch (only after everything above is ticked)
Suggested priority by value/effort: dark mode → filter All/Open/Done + clear completed → keyboard/a11y labels → CI on push → due dates → drag-reorder → password reset/OAuth → list sharing.
- [ ] S1 Dark mode  - [ ] S2 Filter + clear completed  - [ ] S3 Accessibility  - [ ] S4 CI  - [ ] S5 Due dates  - [ ] S6 Drag reorder  - [ ] S7 Reset/OAuth  - [ ] S8 Sharing
