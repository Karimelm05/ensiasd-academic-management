# Yahya: your tasks

**Your area:** tests, configuration and cleanup of the backend. Your tasks: **T02**, **T04**, **T06**, **T08**, **T13** (stretch), **T14**, **T20**, **T26**. Review: you review **Mostafa's** PRs.

`conftest.py` (T02) is what Karim's and Mostafa's tests depend on, so **T02 comes first and its first half should be merged as soon as possible**.

---

## T02: Pytest suite (due Fri 21:00, effort L)

**Branch:** `feat/pytest-suite` · **Blocks:** Karim's auth tests, Mostafa's validation / conflict / analytics tests.

### What the code looks like today (checked)

`backend/scripts/tests/` has 5 files, but they are not all the same kind:

| File | What it really is |
|---|---|
| `test_advanced_timetable_generator.py` (463 lines) | **real `unittest` tests, 35 asserts.** It calls `create_app('testing')` + `db.create_all()` in `setUpClass` (lines 106-118 and 315-327). `TestingConfig` points to a MySQL database, so it only runs if that exists. pytest collects `unittest` classes, so this one will run as is once the config uses SQLite. |
| `test_phase1.py` (166 lines) | import smoke test, 6 asserts, with a `sys.path` hack. |
| `test_phase2.py`, `test_phase3.py`, `test_phase4.py` (169 / 372 / 534 lines) | **manual scripts**: they call a running server with `requests` and print results. **Zero asserts.** They cannot be "turned into tests" cheaply. |

Good news: `models.py` imports nothing MySQL-specific (JSON is stored in `Text` columns), so **SQLite in memory works**. Caveat: SQLite does not enforce `Enum` values, so tests that check status values must assert the value directly.

### Plan: two PRs

**PR A (tonight, merge fast): `feat/pytest-suite`**

1. `backend/config.py`, `TestingConfig` (line ~31): `SQLALCHEMY_DATABASE_URI = os.environ.get('TEST_DATABASE_URL') or 'sqlite:///:memory:'`, and **`MAIL_SUPPRESS_SEND = True`** (the base config has `False`: tests must never send real emails), and a fixed `SECRET_KEY = 'test-secret'`.
2. New `backend/tests/conftest.py`:

   ```python
   import pytest
   from app import create_app, db

   @pytest.fixture()
   def app():
       app = create_app("testing")
       with app.app_context():
           db.create_all()
           yield app
           db.session.remove()
           db.drop_all()

   @pytest.fixture()
   def client(app):
       return app.test_client()
   ```

3. `backend/pytest.ini`: `[pytest]` / `testpaths = tests`.
4. `backend/requirements-dev.txt`: `-r requirements.txt`, `pytest`, `pytest-cov`.
5. `git mv scripts/tests/test_advanced_timetable_generator.py tests/` (keeps history), run it, fix what fails on SQLite.
6. `git mv scripts/tests/test_phase1.py tests/test_imports.py`, remove the `sys.path` hack.
7. Check `git status` after running: `create_app` writes `backend/.logs.txt`; if it shows up, add it to `backend/.gitignore`.

**PR B (Sat morning): `test/api-smoke`**

1. `tests/test_api_smoke.py` with the Flask `client`: `/health`, login (good and bad password), list majors, create a classroom, create an academic session. Roughly 8 short tests.
2. Delete `scripts/tests/test_phase2.py`, `test_phase3.py`, `test_phase4.py` (manual scripts that need a running server) and say so in the PR and in `OUR_IMPROVEMENTS.md`.
3. After Karim's T01 merges, add the `auth_headers` fixture to `conftest.py`: create a `User(type='admin')` + `Admin` row with `generate_password_hash(...)`, log in through the client, return `{"Authorization": f"Bearer {token}"}`. Tell Karim and Mostafa when it is in.

**Test:** `cd "code source/backend" && pip install -r requirements-dev.txt && pytest -q`; then `pytest --cov=app --cov-report=term` (keep the output for T14).

**PR A title:** `Add pytest configuration with in-memory SQLite and fixtures`
**Description:** what: `conftest.py`, SQLite `TestingConfig`, dev requirements, moved 2 existing test files. Why: tests were scripts that need MySQL or a running server. Test: `pytest -q`.
**OUR_IMPROVEMENTS row:** `Pytest suite | conftest + SQLite config + moved tests (+ smoke tests in PR B) | tests were loose scripts, not runnable by one command | Yahya | #PR`

If 21:00 is not realistic, say it in the group chat now: Mostafa (T05) needs `conftest.py` by Saturday morning.

---

## T04: Delete dead code (due Fri 23:00, effort S)

**Branch:** `refactor/remove-dead-code`

**What to delete.** I grepped the whole repo: none of these is imported by any code (only some docs mention them):

| Path | Why it is dead |
|---|---|
| `backend/app/services/ai_timetable_generator.py` (1,117 lines) | first version of the solver; the controller imports only `AdvancedTimetableGenerator` |
| `backend/check_duplicates.py`, `backend/debug_schedules.py`, `backend/migration_instructions.py` | one-off debug / helper scripts in the backend root |
| `backend/test_api_endpoint.py`, `backend/test_workload_api.py` | manual scripts, not tests |
| `frontend/app/admin/schedules/page.tsx.backup` | leftover backup inside the Next.js router |

**Steps.**
1. Re-check before each delete: `grep -rn "ai_timetable_generator" --include=*.py .` must print nothing (and the same for the other names).
2. `git rm <paths>`.
3. Check the app still starts: `python -c "from app import create_app; create_app('testing')"` and `pytest -q`.
4. **Do not edit `backend/README.md`**: line 99 of its folder tree mentions `ai_timetable_generator.py`, but Mostafa rewrites that README in T11 and will fix that line. The `docs/PHASE*.md` files also mention it: leave them (Mostafa moves them to `legacy/` in T15, a stretch).
5. Not in the list, so **do not delete without asking**: the 6 manual `scripts/test_*.py` scripts and `scripts/test_report.json`.

**PR title:** `Remove unused solver, debug scripts and backup file`
**Description:** list of deleted files with the reason above, plus the grep proof. **OUR_IMPROVEMENTS row:** `Dead code removed | 7 unused files deleted | confusion about which solver is used, clutter | Yahya | #PR`

---

## T06: CORS and secret key (due Sat 11:00, effort S)

**Branch:** `fix/secret-key-cors` · **Depends on:** T02 (for the test). **Files:** `backend/app/__init__.py` (CORS block only), `backend/config.py`.

**What and why.**
- `app/__init__.py` lines 30-34: `CORS(app, origins="*", ..., supports_credentials=True)`. A wildcard origin together with credentials lets any website call the API with the user's credentials; the W3C spec also forbids the combination for browsers.
- `config.py` line 8: `SECRET_KEY = os.environ.get('SECRET_KEY') or 'a-hard-to-guess-string'`. The fallback is a public string in the repo; Karim's tokens (T01) are signed with this key.

**Change.**
1. `CORS_ORIGINS` in `Config`: `os.environ.get('CORS_ORIGINS', 'http://localhost:3000,http://127.0.0.1:3000').split(',')`; use it in the `CORS(...)` call.
2. Remove the `SECRET_KEY` fallback. For `development` and `production`, `create_app` must stop with a clear message if it is missing (`RuntimeError("SECRET_KEY is not set: copy .env.example to .env")`). `TestingConfig` keeps its fixed test key. (Do not generate a random key per start: with the Flask reloader every restart would invalidate all tokens.)
3. Add `CORS_ORIGINS=http://localhost:3000` to `.env.example` (check that its `SECRET_KEY` is only a placeholder).

**Check with curl first and after** (my reading of Flask-CORS is that it echoes the request origin instead of sending `*`, so the browser error described in the audit may not happen; the security problem is real anyway):

```bash
curl -i -X OPTIONS localhost:5000/api/v1/majors \
  -H "Origin: http://evil.test" -H "Access-Control-Request-Method: GET"
# before: Access-Control-Allow-Origin echoes http://evil.test
# after : no Access-Control-Allow-Origin header; with Origin: http://localhost:3000 the header is present
```

**Test:** `tests/test_cors.py` with the same two requests through `client.options(...)`.
**Conflict warning:** Mostafa adds one line near the end of `create_app()` and Karim's hook is in `api.py`; if your PR conflicts, rebase (commands in "Shared context and rules" at the end of this file).
**PR title:** `Restrict CORS origins and require SECRET_KEY from the environment`. **OUR_IMPROVEMENTS row:** `CORS + secret key | explicit origins, no default secret | any origin could call the API; secret was public | Yahya | #PR`

---

## T08: Logging in the solver (due Sat 13:00, effort S)

**Branch:** `refactor/generator-logging` · **File:** `backend/app/services/advanced_timetable_generator.py` **only**.

**What.** The solver has **84 `print(` calls**. The project already has `app/utils/logger.py` (`setup_logger`, writes to `.logs.txt`, with a custom `SUCCESS` level).

**How.**
1. At the top: `import logging` and `logger = logging.getLogger(__name__)`.
2. Mechanical pass: `sed -i -E 's/^(\s*)print\(/\1logger.info(/' app/services/advanced_timetable_generator.py`, then read the diff and switch messages about errors / failures / "no solution" to `logger.error` or `logger.warning`. Keep the message texts.
3. Check: `grep -c "print(" app/services/advanced_timetable_generator.py` gives 0, and the generator tests still pass (`pytest tests/test_advanced_timetable_generator.py`).
4. **Do not touch `timetable_generation_controller.py`** (3 prints in `run_generation`): Mostafa edits that file in T05 and will convert them.

**PR title:** `Replace print calls with logging in the timetable solver`. **OUR_IMPROVEMENTS row:** `Solver logging | 84 print() replaced by logger | no log levels, output lost in production | Yahya | #PR`

---

## T13: STRETCH, `.ics` export (due Sat 17:00, effort M)

**Only if the Sat 14:30 checkpoint passed.** **Branch:** `feat/ics-export` · **Depends on:** T01 (token), T10.

**What.** One endpoint that returns a student's timetable as an iCalendar file that opens in Google / Apple Calendar.

**Where (all new files, so no overlap):**
- `backend/app/services/ical_service.py`: (1) a **pure** function `build_ics(events) -> bytes` built with the `icalendar` package; (2) a function that loads the student's schedules.
- `backend/app/routes/ical_routes.py`: blueprint `ical_bp`, `GET /export/student/<int:student_id>/schedule.ics`, mimetype `text/calendar`, `Content-Disposition: attachment`.
- `backend/app/routes/api.py`: 1 import + `api.register_blueprint(ical_bp)` (rebase if Karim's hook is already merged).
- `backend/requirements.txt`: `icalendar` (last line).
- `backend/tests/test_ical.py`.

**How the student's schedules are found** (copy this logic, **do not import or edit** `timetable_generation_controller.py`, Mostafa edits it): `Student.major_id` -> `Module.major_id` -> `ModuleElement.module_id` -> `ProfessorModuleElement.module_element_id` -> `Schedule.professor_module_element_id`, filtered on `Schedule.status == 'published'`. Same chain as `get_schedules_by_student` (line 972 of that controller), without its weekly de-duplication: **one VEVENT per `Schedule` row**.
Event fields: `SUMMARY` = module name + session type (`schedule.session_type`), `DTSTART/DTEND` = `schedule.date` + `start_time` / `end_time`, `LOCATION` = `schedule.room.name`, `DESCRIPTION` = professor name. Optional: a 15-minute `VALARM`.

**Test.** Unit-test `build_ics` with plain objects: output contains `BEGIN:VCALENDAR`, one `BEGIN:VEVENT` per input, the right `SUMMARY`. No database needed.
**Limits to state in the PR:** a plain browser link cannot send the `Authorization` header, so there is no download button in the frontend; test with `curl -H "Authorization: Bearer $TOKEN" .../schedule.ics -o test.ics`.

**PR title:** `Add .ics export of a student's timetable`. **OUR_IMPROVEMENTS row:** `iCalendar export | /export/student/<id>/schedule.ics | students can sync the timetable to a phone | Yahya | #PR`

---

## T14: Numbers and screenshots for the slides (due Sat 18:00, effort S)

No code. Run, then put the results in a small table (before / after) for Mostafa and the report:

```bash
cd ensiasd-academic-management
git diff --shortstat v1-g1-original..main                 # files changed, lines added / removed
git log --oneline v1-g1-original..main | wc -l            # number of commits
cd "code source/backend" && pytest -q --cov=app --cov-report=term | tail -25
grep -rc "print(" app | grep -v ":0"                       # remaining print calls
```

| Item | Original (G1) | Ours |
|---|---|---|
| automated tests | 1 unittest file needing MySQL + 4 manual scripts | `pytest`: N tests, X % coverage |
| unused files | 7 | 0 |
| `print()` in the solver | 84 | 0 |
| API authentication | none | token + roles |

Take 3-4 screenshots: `pytest` green, the coverage table, the GitHub PR list, the `OUR_IMPROVEMENTS.md` table. Send them to Mostafa.

## T20: your report sections, in French (Sun 10:00)

In `report/sections/yahya.md` (Karim assembles): tests (why SQLite, what is covered, coverage number), cleanup (what was removed and the grep proof), CORS and secret key (the curl before / after), logging, and the `.ics` export if it was finished.

## T26: Demo on a clean clone (Sun 15:00, effort S)

Prove that a stranger can run the project **by following the README only**:

```bash
cd /tmp && git clone https://github.com/Karimelm05/ensiasd-academic-management.git demo
cd demo/"code source"/backend
python -m venv .venv && source .venv/bin/activate && pip install -r requirements-dev.txt
cp .env.example .env        # edit SECRET_KEY and the database URL
pytest -q                   # must be green
python run.py               # then in another terminal: cd ../frontend && pnpm install && pnpm dev
```

Log in as the 3 roles, generate a timetable once. Any step that fails is a README bug: tell Mostafa, who may fix the README (docs only) after the freeze. A code problem found now is **not fixed** after the freeze: tell Karim and write it down as a known limitation for the oral presentation.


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

