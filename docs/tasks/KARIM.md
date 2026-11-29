# Karim: your tasks

**Your area:** security (auth), migrations, the frontend client, the report, and the final integration. Your tasks: **T00** (setup, new), **T01**, **T07**, **T12** (stretch), **T16**, **T19**, **T22**, **T24**, **T27**. Review: you review **Yahya's** PRs.

---

## T00: Setup PR (new, about 20 min, do it first)

**Why.** Everyone's PR appends a row to `docs/OUR_IMPROVEMENTS.md`, and the file does not exist yet. Until it is merged, the others' PRs would each create it and conflict.

**Branch:** `docs/setup-improvements-log` · **Files (new):** `docs/OUR_IMPROVEMENTS.md`, `docs/tasks/KARIM.md`, `docs/tasks/YAHYA.md`, `docs/tasks/MOSTAFA.md`.

`docs/OUR_IMPROVEMENTS.md` skeleton:

```markdown
# What we changed (v2) compared to the G1 original (tag `v1-g1-original`)

The original project was written by the G1 team. This file lists only OUR changes.

| # | Task | What changed | Why | Who | PR |
|---|------|--------------|-----|-----|----|
```

Then: merge it (Yahya or Mostafa reviews), and in GitHub **Settings -> Branches** add the rule on `main` (PR + 1 approval), if your plan allows it. PR title: `Add improvements log and team task briefs`.

---

## T01: Authentication with a token (due Fri 21:00, effort L)

**Branch:** `feat/token-auth` · **Depends on:** nothing · **Blocks:** Mostafa's analytics (T09), Yahya's ics (T13).

### What and why

Today `login()` returns the user but no token, and no route checks anything. Goal: login returns a signed token, the frontend sends it on every call, and the API refuses calls without it.

**Rules to implement** (these are verified against the routes):

| Request | Result |
|---|---|
| `OPTIONS` (CORS preflight) | always allowed. **If you forget this, the browser's preflight gets 401 and the whole frontend breaks.** |
| `POST /auth/login`, `POST /auth/logout`, `POST /admin/login` | allowed without a token |
| any other call without `Authorization: Bearer <token>` | `401 {"error": "Authentication required"}` |
| path starting with `/admin` or `/analytics` | role must be `admin` (any method), else `403` |
| `/professor-dashboard/*` | role `professor` or `admin`, else `403` |
| any `POST`, `PUT`, `DELETE` | role must be `admin`, else `403` (all 54 write routes are admin routes) |
| other `GET` | any logged-in role |

`/health` is in another blueprint (`main`) and stays open.

### Where (backend)

1. **New file `backend/app/utils/auth.py`:** `create_token(user) -> str`, `verify_token(token, max_age=8*3600) -> dict | None`, and the check function used by the hook. Use `itsdangerous.URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="auth-token")` with payload `{"uid": user.id, "role": user.type}`. `itsdangerous` ships with Flask: **no new dependency**.
2. **`backend/app/controllers/auth_controller.py`, function `login()`:** add `'token': create_token(user)` to `response_data` (before the role-specific blocks). Existing keys stay as they are.
3. **`backend/app/controllers/admin/admin_controller.py`, `admin_login()` (line 17):** same, return a token too (or leave the route open and tell me: it is a second, unused login door).
4. **`backend/app/routes/api.py`:** after `api = Blueprint('api', __name__)` (line 31), add `@api.before_request` calling your check; store the payload in `g.current_user`. Use `request.method`, `request.endpoint` and `request.path` for the table above. Keep it in this file only.
5. **Kill switch for the demo:** read `AUTH_ENABLED` with `os.environ.get("AUTH_ENABLED", "true")` *inside `auth.py`*. **Do not add it to `config.py`**, Yahya edits that file (T02, T06).

Note: Yahya's T06 removes the default `SECRET_KEY`, so tokens are signed with the value in `.env`. Check that `.env.example` has a placeholder, and that your own `.env` has a real value.

### Where (frontend)

All API calls go through two files, so the change is small:

1. **`frontend/app/page.tsx`, `handleLogin` (lines 39-70):** right after `authLogin(...)` returns, `localStorage.setItem("token", response.token)`.
2. **`frontend/lib/api.ts`:** add `token: string` to the `AuthLoginResponse` type; add a small `authHeaders()` helper and use it in **`apiGet` (line 101), `apiPost` (120), `apiPut` (558), `apiDelete` (580)**. On `res.status === 401`: remove the stored items and go to `/`.
3. **`frontend/lib/axios.ts`:** the request interceptor has the comment "You can add auth headers here": add the `Authorization` header there. Add the same 401 handling in the response interceptor. This covers the 7 files that import axios directly.
4. **`frontend/components/dashboard-header.tsx` (lines 135-137):** logout must also `removeItem("token")`.

`allow_headers` already contains `Authorization` in the CORS block, and `credentials: "include"` can stay.

### How to test

```bash
# get a token (adapt the email/password of a seeded or created user)
TOKEN=$(curl -s -X POST localhost:5000/api/v1/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"<email>","password":"<password>"}' | python -c 'import sys,json;print(json.load(sys.stdin)["token"])')
curl -i localhost:5000/api/v1/majors                                  # 401
curl -i -H "Authorization: Bearer $TOKEN" localhost:5000/api/v1/majors   # 200
```

To get users: `python -m scripts.seed.seed_all` (see `backend/README.md`) or `python scripts/create_admin.py`. In the browser, log in as the 3 roles and open one page each (admin dashboard, professor schedule, student schedule); they must still load.

**Automated:** `backend/tests/test_auth.py` (needs Yahya's `conftest.py`): good login returns a token; wrong password gives 401; no token gives 401; student token on a POST gives 403; admin token on a POST is not 401/403; `OPTIONS` without token is not 401. Also add a test that `AUTH_ENABLED=false` lets requests through.

### PR

**Title:** `Add token authentication to the API and the frontend client`

> **What:** login returns a signed token; a `before_request` hook on the API blueprint checks it and applies role rules (admin-only writes, admin-only `/admin` and `/analytics`); the frontend sends `Authorization: Bearer` from `lib/api.ts` and `lib/axios.ts`.
> **Why:** the original API had no authentication at all, so anyone could call every admin route.
> **How to test:** the curl commands above, the 3 roles in the browser, `pytest backend/tests/test_auth.py`.
> Response shape of `/auth/login` only gains a `token` field; `lib/api.ts` is updated in this PR.

**OUR_IMPROVEMENTS row:** `Token auth | login returns signed token, API hook enforces roles, frontend sends Bearer | API was open to anyone | Karim | #PR`

**Don't touch:** `config.py`, `app/__init__.py`, `controllers/admin/*` other than `admin_controller.py`.

---

## T07: Migrations check (due Sat 12:00, effort M)

**Branch:** `fix/migration-heads` · **Files:** `docs/MIGRATIONS.md` (new), maybe files in `backend/migrations/versions/`.

### What and why

I checked the chain. It has **one head, `e3c92af91574`**, so there is no multiple-heads problem. But phases 4, 5 and 6 were each written twice, with two merge revisions:

```
11d8d0c8d40c initial
  -> ed318cf884e5 (phase 1) -> a1e4b787fe0a (2) -> b2f5c896de1b (3) -> c3d6e897fg2c (4)
c3d6e897fg2c -> 182c02f77b0c   (phase 4, written again)
c3d6e897fg2c -> d4f6g908hj3d   (phase 5) -> e5g7h019ik4e (phase 6)
merge c4a6979dad5d  (d4f6g908hj3d + 182c02f77b0c) -> cb7e222b9273 (phase 5, written again)
merge f8h9i020jl5f  (cb7e222b9273 + e5g7h019ik4e) -> e3c92af91574 (phase 6, written again)   <- HEAD
```

Nobody has proved that `upgrade` works on an **empty** database, and the documented setup (`flask init-db`, `python run.py`) uses `db.create_all()` and never runs the migrations. So the migrations may be broken or may build a different schema than the models.

### Steps

```bash
mysql -u root -p -e "CREATE DATABASE mig_a CHARACTER SET utf8mb4; CREATE DATABASE mig_b CHARACTER SET utf8mb4;"
cd "code source/backend" && source .venv/bin/activate
# A: migrations on an empty DB
DEV_DATABASE_URL='mysql+mysqlconnector://root:<pw>@localhost/mig_a' flask --app run db upgrade
DEV_DATABASE_URL='mysql+mysqlconnector://root:<pw>@localhost/mig_a' flask --app run db heads     # expect e3c92af91574
# B: tables built from the models
DEV_DATABASE_URL='mysql+mysqlconnector://root:<pw>@localhost/mig_b' flask --app run init-db
```

Then compare A and B (tables and columns). A 10-line script with `sqlalchemy.inspect(engine).get_table_names()` and `get_columns(table)` is enough.

**Outcomes:**
- Upgrade works and schemas match: write `docs/MIGRATIONS.md` (install steps that work, the head id, the "phases written twice" note). Done.
- Upgrade fails on a revision (probably "table/column already exists"): find which with `flask --app run db upgrade <rev>` step by step; fix that migration (guard with `inspector`, or remove the duplicate branch) and re-test. **Time-box: 90 minutes.** If still broken, document `init-db` as the supported setup and list the broken revision in `MIGRATIONS.md`: that is an honest result for the report.

**PR title:** `Verify Alembic migrations on an empty database and document setup`
**PR description:** what you ran, the result (head id, A/B comparison), what was fixed.
**OUR_IMPROVEMENTS row:** `Migrations verified | upgrade tested on empty DB, compared with create_all, documented | nobody had proved the chain works | Karim | #PR`

---

## T12: STRETCH, API client cleanup (due Sat 17:00, effort M)

**Only if the Sat 14:30 checkpoint passed.** **Branch:** `refactor/api-client` · **Depends on:** T01 (same files).

**What.** Two HTTP clients coexist and nothing enforces one: `lib/api.ts` (hardcoded `http://localhost:5000/api/v1`, line 2) and `lib/axios.ts` (reads `process.env.FLASK_API_URL`, line 5). In Next.js, variables used in the browser must start with `NEXT_PUBLIC_`, so `FLASK_API_URL` is `undefined` in client components and the axios client silently falls back to localhost.

**Where.**
1. One base URL: `const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:5000/api/v1"` in `lib/api.ts`; `lib/axios.ts` uses the same variable. Add `NEXT_PUBLIC_API_URL=http://localhost:5000/api/v1` to `frontend/.env.example` (create it; `.gitignore` already allows `.env.example`).
2. **7 files / 17 calls** use axios directly: `app/admin/schedules/page.tsx` (9 calls), `app/admin/schedules/conflicts-manager.tsx` (3), `app/admin/logs/page.tsx`, `app/student/page.tsx`, `app/student/schedule/page.tsx`, `app/professor/page.tsx`, `app/professor/schedule/page.tsx` (1 each). Move them into typed functions in `lib/api.ts`, one file at a time, and test each page.
3. **Not in scope:** the mock student notifications (`app/student/notifications/page.tsx` uses `mockNotifications` from `lib/data.ts`). **The backend has no notifications endpoint**, so that needs a new API; leave it and mention it in the report as known limitation.

**PR title:** `Unify the frontend API client and use NEXT_PUBLIC_API_URL`. **Test:** open each of the 7 pages as the right role.

---

## T16: Review and merge (due Sat 19:30, effort M)

Order: auth (T01) -> pytest (T02) -> validation (T03) -> cleanup (T04) -> conflict fix (T05) -> CORS (T06) -> logging (T08) -> analytics (T09) -> READMEs (T11) -> stretch. After each merge: `git switch main && git pull && cd "code source/backend" && pytest -q`. If `main` is red, revert that PR (`git revert -m 1 <merge-sha>`), do not patch under pressure. Check `docs/OUR_IMPROVEMENTS.md` has **one row per merged PR**, and that stretch PRs not finished by 19:30 are closed, not merged half-done. At **20:00 nobody merges code any more.**

## T19: Report skeleton, in French (due Sat 22:00)

Create `report/` at the repo root. Choose the format once (LaTeX is possible: the G1 report `backend/docs/academic_report.tex` and `references.bib` can inspire the structure, but write a **new** file) and tell the others the file name. To avoid git conflicts, each person writes **their own section file** (`report/sections/karim.md`, `yahya.md`, `mostafa.md`) and you assemble. Skeleton:

1. Introduction: the G1 project, what it does, **explicit credit to the G1 team**, our goal.
2. Méthodologie: audit first, one branch + PR per change, review, tests, `OUR_IMPROVEMENTS.md`.
3. Audit: the problems we found (use the audit list).
4. Améliorations (one subsection per person, from `OUR_IMPROVEMENTS.md`).
5. Résultats: tests, coverage, files removed (Yahya's numbers, T14).
6. Perspectives: weighted objective, rescheduling, async generation (Mostafa writes it).
7. Conclusion.

## T22: your report sections (Sun 10:00): authentication, migrations, frontend client. Include the roles table above and the A/B schema comparison result.

## T24: Compile the report PDF (Sun 13:00)

Collect the 3 section files, assemble, read once for consistency, export the PDF. Check that G1 is credited and that every claim matches `OUR_IMPROVEMENTS.md`.

## T27: Tag and submit (Sun 17:00)

```bash
git switch main && git pull
git tag v1.0-submission && git push origin v1.0-submission
```

Submit code, report, presentation. **Confirm the official submission time with the teacher** (17:00 is only our internal deadline).


---

## Shared context and rules (identical in the three briefs)

**Project.** We improve an existing project, *ENSIASD Academic Management System* (timetable generation for admin / professor / student). The original code was written by the **G1 team**. It is in the repo as the first commit (tag `v1-g1-original`). Everything we change must be recorded, and nothing of theirs is presented as ours.

**Deadlines.** Merge checkpoint **Sat 14 Nov 14:30** · code freeze **Sat 14 Nov 20:00** · submission **Sun 15 Nov** (code + report + presentation). The shared task sheet has the same tasks as this file; update the *Status* column when you start / open a PR / finish.

**Repo:** `https://github.com/Karimelm05/ensiasd-academic-management` (private). Folders that matter:

```
code source/backend/    Flask 3 + SQLAlchemy 2 + MySQL + OR-Tools   (flow: routes -> controllers -> services -> models.py)
code source/frontend/   Next.js 16 + React 19 + TypeScript          (every API call goes through lib/api.ts or lib/axios.ts)
docs/                   OUR docs (new, repo root): OUR_IMPROVEMENTS.md, MIGRATIONS.md, tasks/ (these briefs)
presentations/          G1's original deck. Do not overwrite it: ours is a new file.
```

The folder name `code source` has a space: always quote it.

### Working rules

1. **One branch per task**, name given in the task. Nobody pushes to `main`.
2. **One pull request per task**, reviewed by a teammate before merge. Review rotation: **Karim reviews Yahya, Yahya reviews Mostafa, Mostafa reviews Karim.**
3. Commit messages: short, imperative, one logical change per commit ("Add pytest for conflict resolution").
4. **Every PR also adds one row to `docs/OUR_IMPROVEMENTS.md`** (what, why, who). We use that file for the report and the slides. Write it in the same PR as the change.
5. Never commit `.env`, secrets, `.venv`, `node_modules`, database dumps.
6. **If you change an API response, update `frontend/lib/api.ts` in the same PR.** (None of the tasks below should need it.)
7. Python style: PEP 8, type hints on new functions, a docstring on each, clear names. Add a pytest test for what you change.

### Git sequence for each task (Linux; the same commands work in Windows PowerShell)

```bash
git switch main && git pull
git switch -c <branch-from-the-task>
# ... work, then run the tests ...
git add -A && git status                 # read the list: no .env, no .venv
git commit -m "<imperative message>"
git push -u origin <branch>
gh pr create --title "<PR title>" --body "<PR description>"      # or open it on GitHub
# when review asks for changes: commit + git push, same branch
```

If the PR says it conflicts with `main` (see "Shared files" below):

```bash
git fetch origin && git rebase origin/main     # fix the conflict markers, then:
git add <files> && git rebase --continue
git push --force-with-lease
```

### Shared files (the only ones two people touch)

| File | Who edits what |
|---|---|
| `backend/app/__init__.py` | Yahya: the `CORS(...)` block and the SECRET_KEY check. Mostafa: **one line** just before `return app`. |
| `backend/app/routes/api.py` | Karim: the `before_request` auth hook. Mostafa: 1 import + 1 `register_blueprint` (analytics). Yahya: 1 import + 1 `register_blueprint` (ics). |
| `backend/requirements.txt` | Mostafa: `pandas`, `matplotlib`. Yahya: `icalendar`. One line each, at the end. |
| `docs/OUR_IMPROVEMENTS.md` | Everyone appends **one row at the end of the table**. |

Whoever merges second rebases first (commands above). Everything else has a single owner.

### Local setup (Linux first, Windows in the comment)

```bash
git clone https://github.com/Karimelm05/ensiasd-academic-management.git
cd ensiasd-academic-management/"code source"/backend
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env                                  # Windows: copy .env.example .env ; then edit it
```

Backend: `python run.py` (port 5000). Frontend: `cd ../frontend && pnpm install && pnpm dev` (port 3000). Real MySQL is only needed to run the app; **tests use SQLite in memory** (Yahya's `conftest.py`).

### What the code looks like today (verified in the original code)

- `POST /api/v1/auth/login` checks the password and returns the user, **but no token or session**. Today anyone can call every route.
- All 54 write routes (24 POST, 14 PUT, 16 DELETE) live in `backend/app/routes/admin/`. The only other POST routes are `/auth/login` and `/auth/logout`. No student or professor route writes anything.
- Tests are loose scripts in `backend/scripts/tests/`; only one of them (`test_advanced_timetable_generator.py`) has real asserts.
- `flask init-db` and the first start of `python run.py` build the tables with `db.create_all()`. The Alembic migrations are only used by `flask deploy`.
- Only `advanced_timetable_generator.py` is used. `ai_timetable_generator.py` is imported by nothing.

---

