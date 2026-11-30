# Mostafa: your tasks

**Your area:** input validation, the conflict-resolution bugs from your audit, pandas analytics, READMEs, slides. Your tasks: **T03**, **T05**, **T09**, **T11**, **T15** (stretch), **T18**, **T21**, **T23**. Review: you review **Karim's** PRs.

Your audit (`CODE_ANALYSIS_AND_BUG_FIXES.md`) was checked against the code: bugs 1, 2 and 4 are real and are in T05; bug 3 (CORS) and the dead files are covered by Yahya (T06, T04); the `NEXT_PUBLIC_` problem is in Karim's stretch task T12. Credit your audit in `OUR_IMPROVEMENTS.md`.

---

## T03: Input validation (due Fri 22:00, effort M)

**Branch:** `feat/input-validation` · **Depends on:** T02 for the API test (the pure-function tests do not need it).

### What the code does today

The create handlers only check that a key exists (`'name' not in data`). Nothing checks an email format (`create_professor` just needs `email` to be present; `create_student` invents one if missing), a classroom `capacity`, or that a session's `start_date` is before `end_date`.

### Where

1. **New `backend/app/utils/validators.py`:** `class ValidationError(ValueError)` and small pure functions: `validate_email(value)`, `validate_positive_int(value, field)`, `validate_date_range(start, end)`, `validate_required(data, fields)`. Each raises `ValidationError("<readable message>")`, and returns the cleaned value.
2. **Wire them in these 4 controllers (and their `update_*`):**

   | File | Create (line) | Update (line) | What to validate |
   |---|---|---|---|
   | `controllers/admin/student_controller.py` | 180 | 667 | `email` format (when given), `major_id` int |
   | `controllers/admin/professor_controller.py` | 74 | 269 | `email` required + format |
   | `controllers/admin/classroom_controller.py` | 6 | 89 | `name` not empty, `capacity` positive int |
   | `controllers/admin/academic_session_controller.py` | 7 | 139 | `start_date` before `end_date` |

3. **Gotcha:** each of these functions is wrapped in `try: ... except Exception as e: ... return 500`. A `ValidationError` raised inside would be swallowed and become a **500**. So add `except ValidationError as e: return jsonify({'error': str(e)}), 400` **before** the generic `except Exception`.
4. As a safety net, register an error handler for `ValidationError` in a small function (for example `register_error_handlers(app)` in `validators.py`) and call it with **one line just before `return app`** in `app/__init__.py` (line 43). That is the only edit you make in that file.
5. The error body must stay `{"error": "..."}`: `lib/api.ts` reads `data.error || data.message`, so the frontend needs no change.

### Tests

- `tests/test_validators.py`: pure functions, no app (valid and invalid email, `capacity=0`, `capacity="abc"`, end before start).
- API test (needs `conftest.py`, and the `auth_headers` fixture once Karim's T01 is in): `POST` a professor with email `"not-an-email"` returns **400** with a clear `error`; `POST` a valid one returns 201.

**PR title:** `Validate emails, capacities and date ranges on admin create/update`
**Description:** what / why (only presence was checked) / how to test (`pytest tests/test_validators.py`). **OUR_IMPROVEMENTS row:** `Input validation | validators.py + 4 controllers + 400 errors | bad data reached the database | Mostafa | #PR`
**Course:** chapter III (tests) for the pytest part.

---

## T05: Fix conflict resolution (due Sat 11:00, effort M)

**Branch:** `fix/conflict-resolution` · **Depends on:** T02 · **File:** `backend/app/controllers/admin/timetable_generation_controller.py` (nobody else edits it).

### What is wrong (verified)

| Problem | Where | Effect |
|---|---|---|
| `resolve_conflict` is defined **twice** | line 420 (strategies: change_room, shift_time, change_day, delete_schedule) and line 657 (manual note only) | the second definition replaces the first; the route `/conflicts/<id>/resolve` runs the manual one, so the strategy is never applied |
| status `'resolved'` does not exist | set at lines 438, 449, 455, 461, 507, 521; filtered at 298 and 489. The enum in `models.py` (line ~410) is `pending / auto_resolved / manually_resolved / ignored` | MySQL rejects or truncates the value, and `!= 'resolved'` keeps already-handled conflicts in the list forever. `get_timetable_statistics` (line 707) already counts `auto_resolved` / `manually_resolved`, so the file contradicts itself |
| `run_generation` (line 201) only prints the error | lines 201-212 | if the generator crashes, the request stays `queued` / `in_progress` and the frontend polls forever |
| `request.get_json()` can return `None` | line 424 | `data.get(...)` raises `AttributeError` when the body is empty |

### What to do

1. **One `resolve_conflict`.** Delete the second definition (657-678). Keep the first and add the manual branch to it: when the body has no `strategy`, use `data.get('resolution_status', 'manually_resolved')` (accept only `manually_resolved` or `ignored`), `resolution_notes`, `resolved_by_admin_id`. Use `data = request.get_json(silent=True) or {}`.
2. **Statuses.** Replace every `'resolved'` assignment in the strategies and in `auto_resolve_all_conflicts` by `'auto_resolved'`. Lines 298 and 489: filter `ScheduleConflict.resolution_status == 'pending'`.
3. **Failure recovery** in `run_generation`: in the `except`, call `db.session.rollback()` first, then load the `TimetableGenerationRequest`, set `status = 'failed'`, `error_message = str(e)` and `completed_at = datetime.now()` (all three columns exist, and `'failed'` is in the status enum), commit inside its own try/except. Replace the 3 `print` calls of this file by `current_app.logger` / `logging`.
4. **Check before you copy:** your audit's merged `resolve_conflict` is a good start, but verify it against the models (`conflict.schedule` exists; `date` and `timedelta` are imported at the top). The `delete_schedule` strategy deletes the schedule the conflict points to: check the foreign key behaviour (SQLite does not enforce foreign keys by default, MySQL does) and keep it only if it works.
5. **Response shape stays** `{'message', 'conflict_id', 'strategy'}`: `conflicts-manager.tsx` (line 129) keeps working and `lib/api.ts` is unchanged.

### Tests (`tests/test_conflicts.py`)

SQLite does not enforce enums, so assert the **value** of the status. Minimal rows: `Schedule.session_type` is the only non-nullable column; give the `ScheduleConflict` a valid `conflict_type` from the enum in `models.py` (line ~392).
- `strategy='change_room'` leaves the conflict at `auto_resolved` and updates `schedule.room_id`.
- A body without `strategy` leaves it at `manually_resolved`.
- `get_generation_conflicts` returns only `pending` conflicts after one is resolved.
- `run_generation` with a generator that raises (monkeypatch `AdvancedTimetableGenerator`) leaves the request at `failed` with an `error_message`.
- An empty body returns 400, not 500.

**PR title:** `Fix conflict resolution: single resolve_conflict, valid statuses, failed generations`
**Description:** what / why (3 bugs from the audit, with the line numbers above) / how to test (`pytest tests/test_conflicts.py`, then resolve a conflict from the admin page). **OUR_IMPROVEMENTS row:** `Conflict resolution fixed | one resolve_conflict, valid enum statuses, failed generation recorded | strategies never ran, resolved conflicts never disappeared | Mostafa (audit) | #PR`
**Course:** chapter III (debugging).

---

## T09: Pandas analytics (due Sat 14:00, effort M)

**Branch:** `feat/pandas-analytics` · **Depends on:** T01 (token) and T02 (conftest). **Course: chapter IV (pandas, groupby, pivot_table, matplotlib), the part that fits the module best.**

### Why it is not a duplicate

`GET /professors/workload-summary` (professor_controller.py, line 437) reports **assigned** hours, computed from teaching assignments with weights. Your service reports what is **actually scheduled** (`Schedule` rows). Comparing the two is a result for the report.

### Where (new files, plus 1 import and 1 line in `api.py`)

- `backend/app/services/analytics_service.py`: functions that return plain `dict`s / DataFrames.
- `backend/app/routes/admin/analytics_routes.py`: blueprint `analytics_bp`, `url_prefix='/analytics'`, `GET /overview`. Register in `api.py` with `from app.routes.admin.analytics_routes import analytics_bp` and `api.register_blueprint(analytics_bp)` (import from the module directly, so you do not edit `routes/admin/__init__.py`). Rebase on `main` first if Karim's hook is merged.
- `backend/requirements.txt`: `pandas`, `matplotlib` (last lines).
- `backend/scripts/make_heatmap.py`: saves `docs/images/occupancy_heatmap.png` from the same function (for the report and slides).
- `backend/tests/test_analytics.py`.

**Admin only:** Karim's hook treats the `/analytics` prefix as admin-only, so you do not write a role check; after T01 is merged, test that a student token gets 403.

### Data

Build one DataFrame from an ORM query (portable between MySQL and SQLite). The joins: `Schedule` -> `professor_module_element` -> `professor.user.name` and `module_element.module` (-> `major_id`); `Schedule.room` (name, capacity). Columns: `date, start, end, hours, session_type, professor, room, capacity, module, major_id`. `hours` = end minus start. Some old rows only have the text field `time` ("08:30 - 10:15"): parse it as a fallback (`get_schedules_by_student` does the same). Keep statuses `scheduled`, `published`, `completed`; ignore `cancelled`.

### What the endpoint returns

```json
{ "teaching_hours_per_professor": [{"professor": "...", "scheduled_hours": 12.0, "assigned_hours": 14.0}],
  "sessions_per_type": {"cours": 40, "td": 25, "tp": 12},
  "room_occupancy": {"rooms": [...], "slots": ["Mon 08:30", ...], "matrix": [[0, 1, ...]]},
  "efficiency": {"score": 78.4, "gap_ratio": 0.12, "waste_ratio": 0.31} }
```

`room_occupancy` is `pivot_table(index='room', columns=[weekday, slot], values='hours', aggfunc='sum', fill_value=0)`.

### Efficiency score (suggestion: write your definition in the docstring)

With G = hours of holes / hours of sessions (a hole = a free interval of at least 1 h between two sessions of the same major on the same day, ignoring the lunch break), W = mean over `cours` sessions of max(0, capacity - n_students) / capacity (`n_students` = students of that major), and weights w1, w2 as named constants:

> **score = 100 · (1 − (w1·min(G,1) + w2·W))**, e.g. w1 = 0.6, w2 = 0.4, so score ∈ [0, 100].

This score **measures** what the objective of your report's Perspectives section would **minimise**: Z = w1·Gaps + w2·Waste.

### Tests

Pure function tests on a small hand-made DataFrame (known hours, a known hole, a known waste); one API test for the shape of the JSON; after T01, `403` for a student token.

**PR title:** `Add pandas analytics endpoint: scheduled hours, room occupancy, efficiency score`
**OUR_IMPROVEMENTS row:** `Analytics | pandas service + GET /analytics/overview + heatmap script | no way to measure timetable quality | Mostafa | #PR`

---

## T11: READMEs, Linux first (due Sat 17:00, effort M)

**Branch:** `docs/linux-readme` · **Depends on:** T07 (Karim writes the working migration steps) · **Files:** `code source/backend/README.md` (283 lines), `code source/frontend/README.md` (89 lines).

**What is wrong.** The backend README gives Windows commands first (`.venv\Scripts\activate` at lines 12 and 50-51, `Activate.ps1` at 191-192), points to a Gmail tutorial for the mail settings, and its folder tree (line 99) still lists `ai_timetable_generator.py` (Yahya deletes it; **fix that line**). Nothing says how to run the tests or how login now works.

**Content to cover (Linux first, then a short "Windows" note under each step):**
1. Prerequisites. Arch: `sudo pacman -S python mariadb nodejs pnpm`; start the database: `sudo mariadb-install-db --user=mysql --basedir=/usr --datadir=/var/lib/mysql && sudo systemctl enable --now mariadb`. (The project uses `mysql+mysqlconnector://`; I expect MariaDB to work, but check that the connector connects; if not, say MySQL.)
2. Create the database and a user: `sudo mariadb -e "CREATE DATABASE scheduler_dev CHARACTER SET utf8mb4; CREATE USER 'scheduler'@'localhost' IDENTIFIED BY '<pw>'; GRANT ALL ON scheduler_dev.* TO 'scheduler'@'localhost';"`
3. Virtualenv, `pip install -r requirements.txt`, `cp .env.example .env` and **each variable explained** (`SECRET_KEY` is now required, `DEV_DATABASE_URL` example, `MAIL_*` optional, `CORS_ORIGINS`, `AUTH_ENABLED`).
4. Database setup: copy Karim's result from `docs/MIGRATIONS.md`.
5. Seed data: `python -m scripts.seed.seed_all`. Run: `python run.py`.
6. How to log in (the token flow of T01) and how to run the tests: `pip install -r requirements-dev.txt && pytest -q`.
7. Frontend: `pnpm install`, `pnpm dev`, which URL, and `NEXT_PUBLIC_API_URL` only if Karim's T12 is merged.
8. A short "Troubleshooting" (MySQL not running, missing `SECRET_KEY`).

**Test:** Yahya's clean-clone demo (T26) follows this README on Sunday; make it work word for word. **PR title:** `Rewrite READMEs with Linux-first setup, tests and login`. **OUR_IMPROVEMENTS row:** `READMEs | Linux-first setup, env vars, tests, login | README was Windows-only and out of date | Mostafa | #PR`

---

## T15: STRETCH, legacy docs (due Sat 18:00, effort S)

**Only if the Sat 14:30 checkpoint passed.** **Branch:** `docs/legacy-docs` · **Depends on:** T11 (same folder, the README).

`code source/backend/docs/` holds 22 `PHASE*.md` files plus `IMPLEMENTATION_COMPLETE.md`, `REORGANIZATION_SUMMARY.md` and others. The phrase "production ready" appears **13 times in 10 files** (`README.md`, `PHASE3_OVERVIEW`, `PHASE3_IMPLEMENTATION_SUMMARY`, `PHASE4_IMPLEMENTATION_SUMMARY`, `PHASE5_OVERVIEW`, `PHASE6_IMPLEMENTATION_SUMMARY`, `ADVANCED_TIMETABLE_README`, `ADVANCED_TIMETABLE_GENERATION`, `IMPLEMENTATION_COMPLETE`, `TIMETABLE_COMPARISON`), but the code shows no authentication, no pytest suite and two bugs in conflict handling, so the claim is false.
- `git mv` the `PHASE*.md` (and `IMPLEMENTATION_COMPLETE.md`) into `docs/legacy/`; add `docs/legacy/README.md`: "Archived documentation from the G1 team. Claims such as 'production ready' were not verified; see `docs/OUR_IMPROVEMENTS.md`."
- In the active `backend/README.md`, reword or remove the "production ready" claim. Do not rewrite G1's text in the archived files.

**PR title:** `Archive G1 phase docs and remove unverified production-ready claims`

---

## T18: Draft the slides, in French (due Sat 22:00, effort M)

Create a **new** file (`presentations/presentation_v2.pptx`, or a Slides document); **do not overwrite G1's `presentation.pptx`**. About 11 slides:

1. Titre, with "Basé sur le projet de l'équipe G1".
2. Contexte: what the G1 project does (3 roles, solver), stack.
3. Notre démarche: audit, issues, branches + PR + review, tests, `OUR_IMPROVEMENTS.md`.
4. Audit: the main problems found (from the audit list).
5. Sécurité: token, rôles, CORS *(Karim presents)*.
6. Fiabilité: pytest, nettoyage, logs *(Yahya presents)*.
7. Corrections fonctionnelles: conflits, validation *(you present)*.
8. Analytique: pandas, heatmap, score *(you present)*.
9. Résultats en chiffres (Yahya's table from T14).
10. Perspectives: weighted objective, infeasibility diagnosis, rescheduling.
11. Conclusion, then demo.

## T21: your report sections, in French (Sun 10:00)

In `report/sections/mostafa.md`: validation, the conflict bugs (before / after with the line numbers), analytics (definition of the score, the heatmap image), and **Perspectives**, clearly marked as **not implemented**:
- Weighted objective in OR-Tools CP-SAT: **minimise Z = w1·Gaps + w2·Discomfort + w3·Waste** with `model.Minimize(...)`, instead of only finding a feasible timetable. Your efficiency score is the measuring stick for it.
- Infeasibility diagnosis (which constraints conflict) and smart rescheduling (freeze almost all sessions, move only the affected one).
- Asynchronous generation already exists as a thread plus polling; progress reporting would be the improvement.
These go **beyond the course**: say so.

## T23: Finish the slides (Sun 12:00, effort M)

Add Yahya's numbers and screenshots (T14), your heatmap image, and the final PR list. Check that G1 is credited on slide 1 and that every number matches `OUR_IMPROVEMENTS.md`. Rehearse your slides (7 and 8) for the 14:00 group rehearsal.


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

