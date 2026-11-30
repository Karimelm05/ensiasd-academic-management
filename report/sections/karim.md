### 4.1 Security, migrations and the frontend client (Karim)

#### 4.1.1 Token authentication

**Problem found.** In the G1 code, `POST /api/v1/auth/login` checks the password and returns the user, but no token or session. No route checks anything, so anyone can call every admin route. All 53 write routes (23 POST, 14 PUT, 16 DELETE, excluding the login and logout routes) live under `routes/admin/`.

**What we changed.**

- `POST /auth/login` and `POST /admin/login` now return a `token` field. The other keys of the response do not change.
- The token is produced with `itsdangerous.URLSafeTimedSerializer`, signed with the application `SECRET_KEY` (salt `auth-token`). It carries `{"uid": <user id>, "role": <user type>}` and is valid for 8 hours, checked on the server at every request. `itsdangerous` ships with Flask, so there is no new dependency.
- A `before_request` hook on the API blueprint (`app/utils/auth.py`, function `check_request`, registered in `app/routes/api.py`) applies the rules of the table below.
- An environment switch `AUTH_ENABLED=false`, read inside `auth.py`, disables the check for a demo. It is deliberately not in `config.py`, a file edited by another team member.

| Request | Result |
|--------------------------------------|----------------------------------------|
| `AUTH_ENABLED=false` in the backend environment | everything passes (demo switch) |
| `OPTIONS` (CORS preflight) | always allowed, without a token |
| `POST /auth/login`, `POST /auth/logout`, `POST /admin/login` | allowed without a token |
| missing, unreadable, forged or expired token | `401 {"error": "Authentication required"}` |
| path under `/admin` or `/analytics`, any method | role must be `admin`, else `403` |
| `/professor-dashboard/*` | role `professor` or `admin`, else `403` |
| any other method than GET/HEAD (`POST`, `PUT`, `PATCH`, `DELETE`) | role must be `admin`, else `403` |
| any other `GET` | any logged-in role |
| `/health`, `/`, `/static/*` | outside the API blueprint, so open |

The `OPTIONS` rule matters: the `Authorization` header triggers a CORS preflight on every browser call, and a preflight answered with 401 would break the whole frontend.

**Security follow-ups.** The application now refuses to start with one of the placeholder secret keys printed in the repository, because anyone could sign an administrator token with them, and `.env.example` ships an empty key. We also removed the "Add elements" form of the student courses page: it created course elements, an administrator action, which was an authorization gap.

**Verification.** `tests/test_auth.py` contains 13 tests:

| Group | Tests |
|---|---|
| Login contract (3) | good login returns a token; wrong password gives 401; `POST /admin/login` returns a token |
| Missing or bad token (2) | no token gives 401; forged token gives 401 |
| Role rules (5) | any role can `GET`; student `POST` gives 403; student `GET` under `/admin` gives 403; student on `/professor-dashboard` gives 403; admin `POST` passes |
| Infrastructure (3) | `OPTIONS` preflight without a token is not 401; `/health` stays open; `AUTH_ENABLED=false` lets requests through |

On `main` (commit `ffa1b06`, 30 Nov 2026) they all pass with a plain `pytest`, on the in-memory SQLite database of the test configuration. The rules were also checked against the real URL map of the application (127 URL rules; on 30 Nov all 121 protected method and path pairs answered 401 without a token). A manual test in the browser was run on 18 Nov 2026 with the three roles: logged in as admin, professor and student; dashboards load; `POST /majors` returns 400 as admin (authorised, empty body rejected) and 403 as professor and student; no token gives 401. This test predates the changes made on 29 Nov and was not repeated for them.

#### 4.1.2 Frontend client

All API calls of the frontend go through two files, which kept the change small:

- `lib/api.ts` (four `fetch` helpers: `apiGet`, `apiPost`, `apiPut`, `apiDelete`) sends `Authorization: Bearer <token>` through a shared `authHeaders()` helper.
- `lib/axios.ts` (the axios instance imported by seven files: six pages and the conflicts-manager component) does the same in its request interceptor.
- `lib/session.ts` (new) holds the shared logic: read the token, build the header, clear the session, and handle a 401. Every access to `localStorage` is wrapped in `try/catch`, so a blocked storage (private mode) behaves as "logged out" instead of breaking every request.
- On a 401 (other than from the login routes), the stored session is cleared and the user goes back to the login page. There is no redirect loop: nothing happens if the user is already on `/`.
- At login (`app/page.tsx`), the response must contain a token, the previous session is cleared first, and the token is stored only once the role has been validated.
- At logout (`dashboard-header.tsx`), the session is cleared with the protected `clearSession()` and the user is always redirected, even if the storage throws.
- `AuthLoginResponse` and `AdminLoginResponse` in `lib/api.ts` have `token: string`.

A 403 is not handled globally on purpose: the user stays logged in and the page shows the message "Forbidden".

Unifying the two HTTP clients (an optional task) was not done: they still coexist, and the axios base URL still reads `FLASK_API_URL`, which Next.js does not expose to the browser, so it falls back to `http://localhost:5000/api/v1`.

#### 4.1.3 Migrations

**Question.** The documented setup (`flask --app run init-db`, or `python run.py` when the database does not exist yet) builds the tables with `db.create_all()` and never uses the Alembic migrations, but `flask --app run deploy` runs them. Nobody had shown that the migration chain works.

**Method.** We created empty MariaDB 13.0.2 databases and compared three ways of building them (Python 3.12, Flask-Migrate 4.0.5, Alembic 1.13.1). The live run dates from 15 Nov 2026; on 28 Nov 2026 the static facts (head, branchpoints, revision links, the line numbers of the duplicated operations, `run.py`) were re-checked on `main`. On 30 Nov 2026 the live run was repeated on `main` (commit `6a51813`) with the same errors and schema counts; it showed that `python run.py` creates no tables when the database already exists.

**Result: a negative one.** The chain has a single head, `e3c92af91574`, but phases 4, 5 and 6 of the G1 migrations were each written twice and joined by two merge revisions. **`flask --app run db upgrade` cannot build an empty database.** Every path to the head goes through two revisions, and each fails:

- `e5g7h019ik4e`: `Duplicate column name 'supervisor_id'` (the column is already created by the initial revision);
- `cb7e222b9273`: `Table 'scheduling_constraints' already exists` (already created by `d4f6g908hj3d`).

Because DDL is not transactional in MySQL and MariaDB, a failed upgrade also leaves the database half-migrated. The initial revision alone gives 20 tables and 98 columns, so it is not a snapshot of the final models.

**Supported setup.** `flask --app run init-db` builds 22 tables and 205 columns. After `flask --app run db stamp head`, `flask --app run db current` gives `e3c92af91574` and `flask --app run db check` reports "No new upgrade operations detected", so the models and the database agree. The setup to use is therefore `init-db` then `db stamp head`, and `flask --app run deploy` must not be used on a new database. If the database already exists, `python run.py` creates no tables. This is written in `docs/MIGRATIONS.md`.

**Not done.** We did not fix the G1 migrations: it would mean guarding every operation of the broken revisions or replacing the chain, which changes the G1 history and could not be tested in the time available. `downgrade` was not tested, and only MariaDB was tested, not MySQL 8.

#### 4.1.4 Limitations

- **No token revocation.** A token stays valid for 8 hours after logout or after the user is deleted. Logout only clears the token in the browser.
- **The token is stored in `localStorage`**, so it can be read by any script running in the page after an XSS attack. We accepted this trade-off instead of using an httpOnly cookie.
- **One token for all browser tabs.** Logging in as a student in a second tab replaces the admin token of the first tab, whose write requests then receive 403.
- **No ownership check.** A logged-in professor can read `/professor-dashboard/<id>/modules` and `/stats` of another professor, and any logged-in role can read `/users`, `/students` and `/professors`, which includes the hourly cost of professors (password hashes are not returned).
- A frontend served from an origin that is not listed in `CORS_ORIGINS` (by default `http://localhost:3000` and `http://127.0.0.1:3000`) has its CORS preflights refused.
