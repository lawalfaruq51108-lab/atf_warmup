# Warm Up Exercise Brief: To-Do List Web App
*Dec 9, 2026 · Author: Sami Amegavi · Transcribed from the original PDF*

## Overview
Build and deploy a simple to-do list web app with user accounts. This challenge tests whether your team can take a small, well-understood product from an empty repo to a live, public URL that works for real users. The product is deliberately simple. Focus on how well you build, secure and ship it, not on how many features it has.

By the deadline, submit a live URL, a source code repository and a short README.

## Functional requirements
All items are required. A feature that exists in code but does not work on the live URL counts as missing.

### Authentication
1. A new user can sign up with an email (or username) and password.
2. A registered user can log in and log out.
3. The session persists across page refreshes until the user logs out or it expires.
4. Signed-out visitors cannot see or reach any list data; they are sent to the login page.
5. Login and sign-up show clear errors for wrong credentials, duplicate accounts and empty fields.

### Lists
1. A logged-in user can create a new list with a name.
2. The user can rename a list.
3. The user can delete a list, with a confirmation step.
4. The user sees all of their own lists, and only their own.

### Items
1. The user can add an item to a list.
2. The user can edit an item's text.
3. The user can mark an item as done, and mark it as not done again.
4. Done items are visibly different from open items (e.g. struck through or moved to the bottom).
5. The user can delete an item.
6. Each list shows how many items are open.

### Data
1. All lists and items are stored on the server, not only in the browser.
2. A user who logs in from a different browser or device sees the same lists and items.
3. One user can never read or change another user's data, including by editing URLs or API requests.

## Deployment and technical requirements
The app must be live on a public HTTPS URL that judges can open without installing anything.
- **Hosting:** any platform (Vercel, Netlify, Render, Railway, Fly.io, cloud VM). Must stay up through the judging period.
- **Stack:** any language, framework and database. Managed auth services (Clerk, Auth0, Supabase, Firebase Auth) are allowed.
- **Security:** passwords never stored in plain text; secrets and API keys kept out of the repository; all traffic over HTTPS.
- **Responsive:** usable on a phone screen and a desktop browser.
- **Usability:** a first-time user can sign up, create a list and tick off an item without instructions.
- **Reproducible:** another developer can run the app locally by following the README.

## Stretch goals (optional — only after ALL required features work)
- Due dates on items, with overdue items highlighted
- Reorder items by drag and drop
- Filter a list by All / Open / Done; "clear completed" button
- Password reset by email, or sign-in with Google/GitHub
- Share a list with another user
- Automated tests that run on every push (CI)
- Accessibility: full keyboard use and screen-reader labels
- Dark mode

## Deliverables (all four required; a submission missing the live URL is not judged)
- Live URL of the deployed app
- Repository link (GitHub, GitLab or similar), shared with the judges if private
- README covering: what was built, the stack and hosting used, how to run it locally, and any known issues
- Test account (email and password) with at least one list and a mix of done and open items

Optional: a demo video of no more than 3 minutes.

> **Not stated in the brief:** the submission deadline and how to submit. Ask the project owner (see `docs/SUBMISSION_CHECKLIST.md`).
